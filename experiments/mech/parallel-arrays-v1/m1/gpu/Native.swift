// Independent Apple GPU baseline. Use the full unmasked FP32 SDPA operation.
// The study computes softmax(Q Kᵀ) V, so there is no 1/sqrt(d) multiplier.
import Foundation
import Metal
import MetalPerformanceShaders
import MetalPerformanceShadersGraph

final class Native {
    private let executable: MPSGraphExecutable
    private let inputs: [MPSGraphTensorData]
    private let result: MPSGraphTensorData

    init(device: MTLDevice, n: Int, d: Int, buffers: [MTLBuffer], outputBuffer: MTLBuffer) throws {
        let shape: [NSNumber] = [1, 1, NSNumber(value: n), NSNumber(value: d)]
        let graph = MPSGraph()
        let q = graph.placeholder(shape: shape, dataType: .float32, name: "Q")
        let k = graph.placeholder(shape: shape, dataType: .float32, name: "K")
        let v = graph.placeholder(shape: shape, dataType: .float32, name: "V")
        let output = graph.scaledDotProductAttention(query: q, key: k, value: v,
                                                     scale: 1, name: nil)
        let type = MPSGraphShapedType(shape: shape, dataType: .float32)
        let descriptor = MPSGraphCompilationDescriptor()
        descriptor.waitForCompilationCompletion = true
        executable = graph.compile(with: MPSGraphDevice(mtlDevice: device),
                                   feeds: [q: type, k: type, v: type],
                                   targetTensors: [output], targetOperations: nil,
                                   compilationDescriptor: descriptor)
        // MPSGraph chooses the input order when it compiles a dictionary.
        let order = executable.feedTensors?.compactMap { [q, k, v].firstIndex(of: $0) }
        guard let order, order.sorted() == [0, 1, 2] else {
            throw NSError(domain: "Native", code: 1,
                          userInfo: [NSLocalizedDescriptionKey: "Unexpected MPSGraph input order"])
        }
        inputs = order.map { MPSGraphTensorData(buffers[$0], shape: shape, dataType: .float32) }
        result = MPSGraphTensorData(outputBuffer, shape: shape, dataType: .float32)
    }

    func encode(_ commandBuffer: MPSCommandBuffer) {
        _ = executable.encode(to: commandBuffer, inputs: inputs, results: [result],
                              executionDescriptor: nil)
    }
}
