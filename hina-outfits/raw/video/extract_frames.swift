// 从参考视频按时间点抽帧。
// 用法: swift extract_frames.swift <视频路径> <输出目录> name:秒[:x,y,w,h 分数裁剪] ...
import AVFoundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
guard args.count >= 4 else {
    FileHandle.standardError.write("usage: extract_frames.swift <video> <outdir> name:sec[:x,y,w,h] ...\n".data(using: .utf8)!)
    exit(2)
}

let input = URL(fileURLWithPath: args[1])
let outDir = URL(fileURLWithPath: args[2])
let asset = AVURLAsset(url: input)
let gen = AVAssetImageGenerator(asset: asset)
gen.requestedTimeToleranceBefore = .zero
gen.requestedTimeToleranceAfter = .zero
gen.appliesPreferredTrackTransform = true

for i in 3..<args.count {
    let parts = args[i].split(separator: ":")
    let name = String(parts[0])
    guard parts.count >= 2, let secs = Double(parts[1]) else {
        print("skip \(args[i])")
        continue
    }
    let time = CMTime(seconds: secs, preferredTimescale: 600)
    do {
        var cg = try gen.copyCGImage(at: time, actualTime: nil)
        if parts.count >= 3 {
            let c = parts[2].split(separator: ",").compactMap { Double($0) }
            if c.count == 4 {
                let rect = CGRect(x: CGFloat(c[0]) * CGFloat(cg.width),
                                  y: CGFloat(c[1]) * CGFloat(cg.height),
                                  width: CGFloat(c[2]) * CGFloat(cg.width),
                                  height: CGFloat(c[3]) * CGFloat(cg.height)).integral
                if let cropped = cg.cropping(to: rect) { cg = cropped }
            }
        }
        let out = outDir.appendingPathComponent("\(name).jpg")
        guard let dest = CGImageDestinationCreateWithURL(out as CFURL, UTType.jpeg.identifier as CFString, 1, nil) else {
            print("fail \(name): cannot create destination")
            continue
        }
        CGImageDestinationAddImage(dest, cg, [kCGImageDestinationLossyCompressionQuality: 0.95] as CFDictionary)
        let ok = CGImageDestinationFinalize(dest)
        print("\(ok ? "ok" : "fail") \(name) t=\(secs) \(cg.width)x\(cg.height)")
    } catch {
        print("fail \(name) t=\(secs): \(error)")
    }
}
