// Resident buffers, identical submission boundaries, rotated launch order.
// Usage: compare COMPILED_DIRECTORY N D PAIRS
import Foundation
import Metal
import MetalPerformanceShaders

func compare() throws {
    let args = CommandLine.arguments
    guard args.count == 5, let n = Int(args[2]), let d = Int(args[3]),
          let calls = Int(args[4]), calls > 0, n > 0, d > 0, n <= 16_777_216 / d,
          let device = MTLCreateSystemDefaultDevice(), let queue = device.makeCommandQueue()
    else { throw ArrayFailure("expected directory, n, d, positive calls, and a Metal device") }
    let dir = URL(fileURLWithPath: args[1])
    let data = try Data(contentsOf: dir.appendingPathComponent("input.bin"))
    let bytes = n * d * MemoryLayout<Float>.stride
    guard data.count == 3 * bytes else { throw ArrayFailure("invalid input size") }
    var inputs = [String: MTLBuffer]()
    for (i, name) in ["Q", "K", "V"].enumerated() {
        inputs[name] = data.withUnsafeBytes { ptr in
            device.makeBuffer(bytes: ptr.baseAddress!.advanced(by: i * bytes),
                              length: bytes, options: .storageModeShared)
        }
    }
    guard let q = inputs["Q"], let k = inputs["K"], let v = inputs["V"],
          let a = device.makeBuffer(length: bytes, options: .storageModeShared),
          let b = device.makeBuffer(length: bytes, options: .storageModeShared)
    else { throw ArrayFailure("cannot allocate buffers") }
    let mech = try MetalArray(device: device, directory: dir, inputs: inputs,
                              scalars: ["count": UInt64(n)], output: a)
    let native = try Native(device: device, n: n, d: d, buffers: [q, k, v], outputBuffer: b)
    var wall = ["mech": [Double](), "native": [Double]()]
    var gpu = wall
    var reference = [String: Data]()
    let warmups = 4
    for i in 0..<(warmups + calls) {
        for name in (i % 2 == 0 ? ["mech", "native"] : ["native", "mech"]) {
            try autoreleasepool {
                // Poison the destination and compare each call against the
                // first result outside the timer. The harness checks every
                // FP32 cell in that result against the CPU and the other GPU.
                let buffer = name == "mech" ? a : b
                memset(buffer.contents(), 0xff, bytes)
                let start = DispatchTime.now().uptimeNanoseconds
                var validate: (() throws -> Void)?
                let cb: MTLCommandBuffer
                if name == "mech" {
                    guard let command = queue.makeCommandBuffer() else { throw ArrayFailure("no command buffer") }
                    #if LEGACY_ARRAY
                    try mech.encode(command)
                    #else
                    validate = try mech.encodeChecked(command)
                    #endif
                    cb = command
                } else {
                    let command = MPSCommandBuffer(from: queue)
                    native.encode(command)
                    cb = command
                }
                cb.commit()
                cb.waitUntilCompleted()
                try validate?()
                let elapsed = Double(DispatchTime.now().uptimeNanoseconds - start) * 1e-9
                guard cb.status == .completed, cb.gpuEndTime > cb.gpuStartTime
                else { throw ArrayFailure("GPU dispatch failed: \(String(describing: cb.error))") }
                let current = Data(bytes: buffer.contents(), count: bytes)
                if let expected = reference[name] {
                    guard current == expected else { throw ArrayFailure("nonrepeatable GPU result") }
                } else {
                    reference[name] = current
                }
                if i >= warmups {
                    wall[name]!.append(elapsed)
                    gpu[name]!.append(cb.gpuEndTime - cb.gpuStartTime)
                }
            }
        }
    }
    for (name, result) in reference {
        try result.write(to: dir.appendingPathComponent(name + ".bin"))
    }
    let record: [String:Any] = ["mech": wall["mech"]!, "native": wall["native"]!,
        "gpu_seconds": gpu, "allocated_after": device.currentAllocatedSize, "device": device.name, "warmups": warmups,
        "order": "alternating, Mech first", "timing": "encode, commit and wait with resident tensors"]
    FileHandle.standardOutput.write(try JSONSerialization.data(withJSONObject: record, options: [.sortedKeys]))
}

do { try compare() } catch {
    FileHandle.standardError.write(Data("\(error)\n".utf8))
    exit(1)
}
