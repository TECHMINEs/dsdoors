// upscale <in.png> <out.png> ... pairs. 4x super-resolution with Apple's VideoToolbox scaler, tiled with overlap.
import VideoToolbox
import CoreGraphics
import ImageIO
import Foundation
import UniformTypeIdentifiers
import Accelerate

@available(macOS 26.0, *)
func run() async throws {
  let T = 640, pad = 32, F = 4
  var config = VTSuperResolutionScalerConfiguration(frameWidth: T, frameHeight: T, scaleFactor: F, inputType: .image, usePrecomputedFlow: false, qualityPrioritization: .normal, revision: VTSuperResolutionScalerConfiguration.defaultRevision)!
  if config.configurationModelStatus != .ready {
    FileHandle.standardError.write("downloading Apple model\n".data(using: .utf8)!)
    try await config.downloadConfigurationModel()
    var n = 0
    while config.configurationModelStatus != .ready && n < 300 { try await Task.sleep(nanoseconds: 1_000_000_000); n += 1
      config = VTSuperResolutionScalerConfiguration(frameWidth: T, frameHeight: T, scaleFactor: F, inputType: .image, usePrecomputedFlow: false, qualityPrioritization: .normal, revision: VTSuperResolutionScalerConfiguration.defaultRevision)! }
    print("model status", config.configurationModelStatus.rawValue)
  }
  let proc = VTFrameProcessor()
  try proc.startSession(configuration: config)
  func buf(_ w: Int, _ h: Int, _ attrs: [String: Any]) -> CVPixelBuffer { var pb: CVPixelBuffer?; var a = attrs; a[kCVPixelBufferIOSurfacePropertiesKey as String] = [:] as [String: Any]; CVPixelBufferCreate(nil, w, h, kCVPixelFormatType_64RGBAHalf, a as CFDictionary, &pb); return pb! }
  let args = Array(CommandLine.arguments.dropFirst())
  var fi = 0
  while fi + 1 < args.count {
    let inP = args[fi], outP = args[fi+1]; fi += 2
    guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: inP) as CFURL, nil), let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { print("bad", inP); continue }
    let w = img.width, h = img.height
    var px = [UInt8](repeating: 0, count: w*h*4)
    let cs = CGColorSpace(name: CGColorSpace.sRGB)!
    px.withUnsafeMutableBytes { p in let c = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w*4, space: cs, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!; c.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h)) }
    var out = [UInt8](repeating: 255, count: w*F*h*F*4)
    let step = T - pad*2
    var ty = 0, tick: Int64 = 0
    while ty < h {
      var tx = 0
      while tx < w {
        let sb = buf(T, T, config.sourcePixelBufferAttributes as! [String: Any])
        CVPixelBufferLockBaseAddress(sb, [])
        let base = CVPixelBufferGetBaseAddress(sb)!, rb = CVPixelBufferGetBytesPerRow(sb)
        for y in 0..<T { let sy = reflect(ty - pad + y, h); let row = base.advanced(by: y*rb).assumingMemoryBound(to: Float16.self)
          for x in 0..<T { let sx = reflect(tx - pad + x, w); let o = (sy*w + sx)*4; row[x*4] = Float16(px[o])/255; row[x*4+1] = Float16(px[o+1])/255; row[x*4+2] = Float16(px[o+2])/255; row[x*4+3] = 1 } }
        CVPixelBufferUnlockBaseAddress(sb, [])
        let db = buf(T*F, T*F, config.destinationPixelBufferAttributes as! [String: Any])
        let sf = VTFrameProcessorFrame(buffer: sb, presentationTimeStamp: CMTime(value: tick, timescale: 30))!
        let df = VTFrameProcessorFrame(buffer: db, presentationTimeStamp: CMTime(value: tick, timescale: 30))!
        tick += 30
        let prm = VTSuperResolutionScalerParameters(sourceFrame: sf, previousFrame: nil, previousOutputFrame: nil, opticalFlow: nil, submissionMode: .random, destinationFrame: df)!
        _ = try await proc.process(parameters: prm)
        CVPixelBufferLockBaseAddress(db, .readOnly)
        let dbase = CVPixelBufferGetBaseAddress(db)!, drb = CVPixelBufferGetBytesPerRow(db)
        let cw = min(step, w - tx), ch = min(step, h - ty)
        for y in 0..<(ch*F) { let row = dbase.advanced(by: (pad*F + y)*drb).assumingMemoryBound(to: Float16.self); var o = ((ty*F + y)*w*F + tx*F)*4
          for x in 0..<(cw*F) { let k = (pad*F + x)*4; out[o] = UInt8(max(0, min(255, Float(row[k])*255 + 0.5))); out[o+1] = UInt8(max(0, min(255, Float(row[k+1])*255 + 0.5))); out[o+2] = UInt8(max(0, min(255, Float(row[k+2])*255 + 0.5))); o += 4 } }
        CVPixelBufferUnlockBaseAddress(db, .readOnly)
        tx += step
      }
      ty += step
    }
    out.withUnsafeMutableBytes { p in let c = CGContext(data: p.baseAddress, width: w*F, height: h*F, bitsPerComponent: 8, bytesPerRow: w*F*4, space: cs, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
      let im = c.makeImage()!
      let isJ = outP.hasSuffix(".jpg")
      let d = CGImageDestinationCreateWithURL(URL(fileURLWithPath: outP) as CFURL, (isJ ? UTType.jpeg : UTType.png).identifier as CFString, 1, nil)!
      CGImageDestinationAddImage(d, im, isJ ? [kCGImageDestinationLossyCompressionQuality: 0.95] as CFDictionary : nil); CGImageDestinationFinalize(d) }
    print("ok", outP, w*F, h*F)
  }
  proc.endSession()
}
func reflect(_ i: Int, _ n: Int) -> Int { var k = i; if n == 1 { return 0 }; while k < 0 || k >= n { if k < 0 { k = -k }; if k >= n { k = 2*n - 2 - k } }; return k }
if #available(macOS 26.0, *) { do { try await run() } catch { print("ERR", error); exit(1) } }
