import Foundation
import Vision
import AppKit
// swiftc -O ocr.swift -o ocr; ./ocr page.png...: every line of type on a page and where it is, as JSON lines
for path in CommandLine.arguments.dropFirst() {
  guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
  let req = VNRecognizeTextRequest(); req.recognitionLevel = .accurate; req.usesLanguageCorrection = false; req.minimumTextHeight = 0.004
  try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
  let W = Double(cg.width), H = Double(cg.height)
  for o in req.results ?? [] {
    guard let c = o.topCandidates(1).first else { continue }
    let s = c.string; var sub: [[String: Any]] = []
    if let r = s.range(of: #"DSW[A-Za-z0-9 .\-]*"#, options: .regularExpression), let b = try? c.boundingBox(for: r) { let q = b.boundingBox; sub.append(["t": String(s[r]), "b": [q.minX * W, (1 - q.maxY) * H, q.width * W, q.height * H]]) }
    let q = o.boundingBox
    let d: [String: Any] = ["f": (path as NSString).lastPathComponent, "t": s, "b": [q.minX * W, (1 - q.maxY) * H, q.width * W, q.height * H], "sub": sub, "w": W, "h": H]
    if let j = try? JSONSerialization.data(withJSONObject: d), let t = String(data: j, encoding: .utf8) { print(t) }
  }
}
