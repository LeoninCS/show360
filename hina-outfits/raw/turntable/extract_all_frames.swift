// 从视频按帧号抽取全部帧（无损 PNG）。
// 用法: swift extract_all_frames.swift <视频路径> <输出目录>
import AVFoundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
guard args.count >= 3 else {
    FileHandle.standardError.write("usage: extract_all_frames.swift <video> <outdir>\n".data(using: .utf8)!)
    exit(2)
}

let input = URL(fileURLWithPath: args[1])
let outDir = URL(fileURLWithPath: args[2])
try? FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)

let asset = AVURLAsset(url: input)
guard let track = asset.tracks(withMediaType: .video).first else {
    FileHandle.standardError.write("no video track\n".data(using: .utf8)!)
    exit(3)
}

let fps = Double(track.nominalFrameRate)
let duration = asset.duration.seconds
let size = track.naturalSize.applying(track.preferredTransform)
let width = Int(abs(size.width).rounded())
let height = Int(abs(size.height).rounded())
print("fps=\(fps) duration=\(duration) size=\(width)x\(height)")

let gen = AVAssetImageGenerator(asset: asset)
gen.requestedTimeToleranceBefore = .zero
gen.requestedTimeToleranceAfter = .zero
gen.appliesPreferredTrackTransform = true

let count = Int((duration * fps).rounded())
var written = 0
for i in 0..<count {
    let t = Double(i) / fps
    let time = CMTime(seconds: t, preferredTimescale: 600)
    do {
        let cg = try gen.copyCGImage(at: time, actualTime: nil)
        let out = outDir.appendingPathComponent(String(format: "f%04d.png", i))
        guard let dest = CGImageDestinationCreateWithURL(out as CFURL, UTType.png.identifier as CFString, 1, nil) else {
            continue
        }
        CGImageDestinationAddImage(dest, cg, nil)
        if CGImageDestinationFinalize(dest) {
            written += 1
        }
    } catch {
        print("fail \(i) t=\(t): \(error)")
    }
}
print("written=\(written) expected=\(count)")
