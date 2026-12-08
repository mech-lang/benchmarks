import AVFoundation
import CoreMedia
import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

enum InspectionError: Error {
    case invalidArguments
    case missingVideo
    case incorrectMedia(String)
    case imageEncoding
}
struct Specification: Decodable {
    let width: Int
    let height: Int
    let fps: Int
    let frameCount: Int
    let checkpoints: Int
    let reviewFrames: [Int]
    let reviewSeconds: [Double]
    let confidenceReviewSecond: Double?
    let highlightReviewSecond: Double?
}
func inspect() throws {
    let args = CommandLine.arguments
    guard args.count == 2 else { throw InspectionError.invalidArguments }
    let folder = URL(fileURLWithPath: args[1], isDirectory: true)
    let video = AVURLAsset(url: folder.appendingPathComponent("polybench-optimization.mp4"))
    let specification = try JSONDecoder().decode(
        Specification.self, from: Data(contentsOf: folder.appendingPathComponent("timing.json")))
    guard let track = video.tracks(withMediaType: .video).first else { throw InspectionError.missingVideo }
    let size = track.naturalSize
    guard Int(size.width) == specification.width, Int(size.height) == specification.height,
          Int(track.nominalFrameRate.rounded()) == specification.fps,
          let description = track.formatDescriptions.first,
          CMFormatDescriptionGetMediaSubType(description as! CMFormatDescription) == kCMVideoCodecType_H264 else {
        throw InspectionError.incorrectMedia("Unexpected encoding parameters")
    }
    let expectedDuration = Double(specification.frameCount) / Double(specification.fps)
    guard abs(video.duration.seconds - expectedDuration) < 0.001 else {
        throw InspectionError.incorrectMedia("Unexpected duration: \(video.duration.seconds)")
    }
    let reader = try AVAssetReader(asset: video)
    let output = AVAssetReaderTrackOutput(track: track, outputSettings: nil)
    reader.add(output)
    guard reader.startReading() else { throw InspectionError.incorrectMedia("Cannot read H.264 samples") }
    var presentationTimes: [Double] = []
    while let sample = output.copyNextSampleBuffer() {
        presentationTimes.append(CMSampleBufferGetPresentationTimeStamp(sample).seconds)
    }
    let shown = Set(presentationTimes.filter { $0 >= 0 && $0 < expectedDuration }.map { Int(($0 * Double(specification.fps)).rounded()) })
    guard reader.status == .completed, shown == Set(0..<specification.frameCount) else {
        let missing = Set(0..<specification.frameCount).subtracting(shown)
        throw InspectionError.incorrectMedia("Unexpected display frame count: \(shown.count) / \(presentationTimes.count). Missing \(missing.sorted().prefix(10)). Start \(presentationTimes.prefix(10)) End \(presentationTimes.suffix(10))")
    }
    let total = shown.count
    let generator = AVAssetImageGenerator(asset: video)
    generator.requestedTimeToleranceBefore = .zero
    generator.requestedTimeToleranceAfter = .zero
    var reviews = zip(specification.reviewFrames, specification.reviewSeconds).map { (String($0.0), $0.1) }
    if let seconds = specification.confidenceReviewSecond {
        reviews.append(("confidence", seconds))
    }
    if let seconds = specification.highlightReviewSecond {
        reviews.append(("final-dots", seconds))
    }
    for (name, seconds) in reviews {
        let time = CMTime(seconds: seconds, preferredTimescale: Int32(specification.fps))
        let image = try generator.copyCGImage(at: time, actualTime: nil)
        let path = folder.appendingPathComponent("decoded-\(name).png")
        guard let destination = CGImageDestinationCreateWithURL(path as CFURL, UTType.png.identifier as CFString, 1, nil) else {
            throw InspectionError.imageEncoding
        }
        CGImageDestinationAddImage(destination, image, nil)
        guard CGImageDestinationFinalize(destination) else { throw InspectionError.imageEncoding }
    }
    print("Confirmed H.264 MP4, \(Int(size.width))×\(Int(size.height)), \(specification.fps) fps, \(total) frames, \(video.duration.seconds) seconds, and decoded \(reviews.count) review frames.")
}

do { try inspect() }
catch {
    fputs("Video inspection failed: \(error)\n", stderr)
    exit(1)
}
