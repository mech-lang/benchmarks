import AVFoundation
import CoreGraphics
import CoreVideo
import Darwin
import Foundation
import ImageIO

enum VideoError: Error {
    case invalidArguments
    case invalidHeader
    case incompleteFrame
    case imageDecode
    case pixelBuffer
    case encoder(String)
}

func run() throws {
    let arguments = CommandLine.arguments
    guard arguments.count == 5, let width = Int(arguments[1]), let height = Int(arguments[2]),
          let fps = Int32(arguments[3]), width > 0, height > 0, fps > 0 else {
        throw VideoError.invalidArguments
    }
    let destination = URL(fileURLWithPath: arguments[4])
    let writer = try AVAssetWriter(outputURL: destination, fileType: .mp4)
    writer.shouldOptimizeForNetworkUse = true
    let input = AVAssetWriterInput(mediaType: .video, outputSettings: [
        AVVideoCodecKey: AVVideoCodecType.h264,
        AVVideoWidthKey: width,
        AVVideoHeightKey: height,
        AVVideoCompressionPropertiesKey: [
            AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel,
            AVVideoAverageBitRateKey: 8_000_000,
            AVVideoMaxKeyFrameIntervalKey: fps * 2,
            AVVideoAllowFrameReorderingKey: false,
            AVVideoExpectedSourceFrameRateKey: fps,
        ],
    ])
    input.expectsMediaDataInRealTime = false
    let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
        kCVPixelBufferWidthKey as String: width,
        kCVPixelBufferHeightKey as String: height,
        kCVPixelBufferIOSurfacePropertiesKey as String: [:],
    ])
    guard writer.canAdd(input) else { throw VideoError.encoder("Cannot add H.264 stream") }
    writer.add(input)
    guard writer.startWriting() else { throw VideoError.encoder(String(describing: writer.error)) }
    writer.startSession(atSourceTime: .zero)
    guard let pool = adaptor.pixelBufferPool else { throw VideoError.pixelBuffer }
    let colorSpace = CGColorSpace(name: CGColorSpace.sRGB)!
    var frameIndex: Int64 = 0
    while true {
        var header = [UInt32](repeating: 0, count: 2)
        let bytes = header.withUnsafeMutableBytes { fread($0.baseAddress, 1, 8, stdin) }
        if bytes == 0 { break }
        guard bytes == 8 else { throw VideoError.invalidHeader }
        let length = Int(UInt32(littleEndian: header[0]))
        let count = Int(UInt32(littleEndian: header[1]))
        guard length > 0, length <= 25_000_000, count > 0, count <= 300 else { throw VideoError.invalidHeader }
        try autoreleasepool {
            var png = Data(count: length)
            let received = png.withUnsafeMutableBytes { fread($0.baseAddress, 1, length, stdin) }
            guard received == length else { throw VideoError.incompleteFrame }
            guard let source = CGImageSourceCreateWithData(png as CFData, nil),
                  let image = CGImageSourceCreateImageAtIndex(source, 0, nil),
                  image.width == width, image.height == height else {
                throw VideoError.imageDecode
            }
            var buffer: CVPixelBuffer?
            guard CVPixelBufferPoolCreatePixelBuffer(nil, pool, &buffer) == kCVReturnSuccess, let buffer else {
                throw VideoError.pixelBuffer
            }
            CVPixelBufferLockBaseAddress(buffer, [])
            let layout = CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue
            let canvas = CGContext(data: CVPixelBufferGetBaseAddress(buffer), width: width, height: height,
                                   bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(buffer),
                                   space: colorSpace, bitmapInfo: layout)
            canvas?.draw(image, in: CGRect(x: 0, y: 0, width: width, height: height))
            CVPixelBufferUnlockBaseAddress(buffer, [])
            guard canvas != nil else { throw VideoError.pixelBuffer }
            for _ in 0..<count {
                while !input.isReadyForMoreMediaData {
                    guard writer.status == .writing else { throw VideoError.encoder(String(describing: writer.error)) }
                    Thread.sleep(forTimeInterval: 0.002)
                }
                let time = CMTime(value: frameIndex, timescale: fps)
                guard adaptor.append(buffer, withPresentationTime: time) else {
                    throw VideoError.encoder(String(describing: writer.error))
                }
                frameIndex += 1
            }
        }
    }
    guard frameIndex > 0 else { throw VideoError.incompleteFrame }
    writer.endSession(atSourceTime: CMTime(value: frameIndex, timescale: fps))
    input.markAsFinished()
    let finished = DispatchSemaphore(value: 0)
    writer.finishWriting { finished.signal() }
    finished.wait()
    guard writer.status == .completed else { throw VideoError.encoder(String(describing: writer.error)) }
    print("Encoded \(frameIndex) frames at \(width)×\(height) and \(fps) fps.")
}

do {
    try run()
} catch {
    fputs("Video encoding failed: \(error)\n", stderr)
    exit(1)
}
