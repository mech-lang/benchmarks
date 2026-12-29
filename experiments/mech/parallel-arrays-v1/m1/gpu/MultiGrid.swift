// Independent Metal V-cycle control. The solver retains only the residual
// and correction for each level, plus the finest solution and immutable RHS.
import Foundation
import Metal

enum Failure: Error { case arguments, device, arithmetic }

@main struct Grid {
    static func main() throws {
        let args = CommandLine.arguments
        guard args.count == 4, let n = Int(args[1]), n >= 4, n <= 512, n.nonzeroBitCount == 1,
              let steps = Int(args[2]), steps > 0 else { throw Failure.arguments }
        guard let device = MTLCreateSystemDefaultDevice(), let queue = device.makeCommandQueue()
        else { throw Failure.device }
        let source = try String(contentsOfFile: args[3], encoding: .utf8)
        let library = try device.makeLibrary(source: source, options: nil)
        func kernel(_ name: String) throws -> MTLComputePipelineState {
            guard let fn = library.makeFunction(name: name) else { throw Failure.device }
            return try device.makeComputePipelineState(function: fn)
        }
        let restrict = try kernel("restrictGrid")
        let interpolate = try kernel("interpolateGrid")
        let subtract = try kernel("subtractGrid")
        let smooth = try kernel("smoothGrid")
        func cube(_ side: Int) throws -> MTLBuffer {
            guard let b = device.makeBuffer(length: 8*side*side*side, options: .storageModeShared)
            else { throw Failure.device }
            return b
        }
        let rhs = try cube(n)
        var at = 0
        while at < rhs.length {
            let count = read(STDIN_FILENO,rhs.contents().advanced(by: at),min(rhs.length-at,1<<20))
            guard count > 0 else { throw Failure.arguments }
            at += count
        }
        var extra: UInt8 = 0
        guard read(STDIN_FILENO,&extra,1) == 0 else { throw Failure.arguments }
        let project = [0.5, 0.25, 0.125, 0.0625]
        let a = [-8.0/3.0, 0.0, 1.0/6.0, 1.0/12.0]
        let s = steps == 4 ? [-3.0/8.0, 1.0/32.0, -1.0/64.0, 0.0]
                           : [-3.0/17.0, 1.0/33.0, -1.0/61.0, 0.0]
        var gpu = 0.0
        let start = DispatchTime.now().uptimeNanoseconds
        let u = try cube(n)
        memset(u.contents(),0,u.length)
        let sides = (1...n.trailingZeroBitCount).map { 1 << $0 }
        let r = try sides.map(cube)
        let z = try sides.map(cube)
        let top = sides.count - 1
        for cycle in 0..<steps {
            try autoreleasepool {
                guard let cmd = queue.makeCommandBuffer(),
                      let enc = cmd.makeComputeCommandEncoder(dispatchType:.serial)
                else { throw Failure.device }
                func call(_ fn: MTLComputePipelineState, _ side: Int, _ weights: [Double],
                          _ inputs: [MTLBuffer], _ action: UInt32 = 0) {
                    var mode = action, width = UInt32(side)
                    enc.setComputePipelineState(fn)
                    for (i, buffer) in inputs.enumerated() {
                        enc.setBuffer(buffer,offset:0,index:i)
                    }
                    enc.setBytes(&mode,length:4,index:3)
                    enc.setBytes(&width,length:4,index:4)
                    weights.withUnsafeBytes { enc.setBytes($0.baseAddress!,length:32,index:5) }
                    let d = fn === restrict ? side/2 : side
                    enc.dispatchThreads(MTLSize(width:d,height:d,depth:d),
                        threadsPerThreadgroup:MTLSize(width:fn.threadExecutionWidth,height:1,depth:1))
                }
                for level in (1...top).reversed() {
                    let input = level == top && cycle == 0 ? rhs : r[level]
                    call(restrict,sides[level],project,[input,r[level-1]])
                }
                call(smooth,2,s,[r[0],z[0],rhs])
                for level in 1...top {
                    let d = sides[level]
                    let v = z[level], b = r[level]
                    call(interpolate,d,project,[z[level-1],v])
                    call(subtract,d,a,[v,b,rhs],level == top && cycle == 0 ? 0 : 1)
                    if level == top {
                        call(smooth,d,s,[b,u,v],2)
                    } else {
                        call(smooth,d,s,[b,v,rhs],1)
                    }
                }
                call(subtract,n,a,[u,r[top],rhs])
                enc.endEncoding()
                cmd.commit()
                cmd.waitUntilCompleted()
                guard cmd.status == .completed else { throw Failure.device }
                gpu += cmd.gpuEndTime - cmd.gpuStartTime
            }
        }
        let final = r[top].contents().assumingMemoryBound(to:Double.self)
        var sum = 0.0
        for i in 0..<(n*n*n) { sum += final[i]*final[i] }
        let residual = sqrt(sum/Double(n*n*n))
        guard residual.isFinite else { throw Failure.arithmetic }
        let elapsed = Double(DispatchTime.now().uptimeNanoseconds - start)*1e-9
        let report: [String:Any] = ["device":device.name, "gpu_seconds":gpu, "seconds":elapsed,
                                     "residual":residual, "submissions":steps]
        print(String(decoding:try JSONSerialization.data(withJSONObject:report,options:.sortedKeys),as:UTF8.self))
    }
}
