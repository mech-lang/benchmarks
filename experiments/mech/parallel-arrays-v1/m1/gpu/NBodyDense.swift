// Handwritten Metal control for small fully materialized interaction grids.
// Match the stream host's timing region and maximum work per submission.
import Foundation
import Metal

enum Failure: Error { case invalidFrame, device, arithmetic }

@main struct Dense {
    static func main() throws {
        let args = CommandLine.arguments
        guard args.count == 4, let n = Int(args[1]), n > 0, n <= 4096, 24*n*n <= 128 << 20
        else { throw Failure.invalidFrame }
        let source = try String(contentsOfFile: args[2], encoding: .utf8)
        let data = FileHandle.standardInput.readDataToEndOfFile()
        guard data.count == 32*n+24 else { throw Failure.invalidFrame }
        func word(_ offset: Int) -> UInt64 {
            data.withUnsafeBytes { $0.loadUnaligned(fromByteOffset: offset, as: UInt64.self) }
        }
        let steps = word(32*n+16)
        guard word(32*n+8) == n, steps > 0 else { throw Failure.invalidFrame }
        guard let device = MTLCreateSystemDefaultDevice(), let queue = device.makeCommandQueue(),
              let frame = data.withUnsafeBytes({ bytes in
                  device.makeBuffer(bytes: bytes.baseAddress!, length: data.count, options: .storageModeShared)
              }),
              var current = device.makeBuffer(length: 48*n, options: .storageModeShared),
              var next = device.makeBuffer(length: 48*n, options: .storageModeShared),
              let terms = device.makeBuffer(length: 24*n*n, options: .storageModePrivate),
              let fault = device.makeBuffer(length: 4, options: .storageModeShared)
        else { throw Failure.device }
        let library = try device.makeLibrary(source: source, options: nil)
        func kernel(_ name: String) throws -> MTLComputePipelineState {
            guard let fn = library.makeFunction(name: name) else { throw Failure.device }
            return try device.makeComputePipelineState(function: fn)
        }
        let initialize = try kernel("initialize")
        let generate = try kernel("generate")
        let integrate = try kernel("integrate")
        let batch = UInt64(min(255,(1 << 24)/(n*n)))
        var gpu = 0.0, completed: UInt64 = 0, submissions = 0
        let start = DispatchTime.now().uptimeNanoseconds
        fault.contents().storeBytes(of: UInt32(0), as: UInt32.self)
        while completed < steps {
            try autoreleasepool {
                guard let cb = queue.makeCommandBuffer(),
                      let enc = cb.makeComputeCommandEncoder(dispatchType: .serial)
                else { throw Failure.device }
                func dispatch(_ fn: MTLComputePipelineState, _ buffers: [MTLBuffer], _ count: Int) {
                    enc.setComputePipelineState(fn)
                    for (i, b) in buffers.enumerated() { enc.setBuffer(b, offset: 0, index: i) }
                    enc.dispatchThreads(MTLSize(width: count, height: 1, depth: 1),
                        threadsPerThreadgroup: MTLSize(width: fn.threadExecutionWidth, height: 1, depth: 1))
                }
                if completed == 0 { dispatch(initialize, [frame,current,fault], 3*n) }
                let count = min(steps-completed,batch)
                for _ in 0..<count {
                    dispatch(generate, [frame,current,terms], n*n)
                    dispatch(integrate, [frame,current,terms,next,fault], 3*n)
                    swap(&current, &next)
                }
                enc.endEncoding()
                cb.commit()
                cb.waitUntilCompleted()
                guard cb.status == .completed else { throw Failure.device }
                guard fault.contents().load(as: UInt32.self) == 0 else { throw Failure.arithmetic }
                gpu += cb.gpuEndTime - cb.gpuStartTime
                completed += count
                submissions += 1
            }
        }
        let elapsed = Double(DispatchTime.now().uptimeNanoseconds - start) * 1e-9
        let report: [String:Any] = ["device":device.name, "gpu_seconds":gpu, "seconds":elapsed,
                                     "paired":false, "submissions":submissions]
        try JSONSerialization.data(withJSONObject:report, options:[.sortedKeys])
            .write(to: URL(fileURLWithPath:args[3]))
        FileHandle.standardOutput.write(Data(bytes:current.contents(),count:24*n))
    }
}
