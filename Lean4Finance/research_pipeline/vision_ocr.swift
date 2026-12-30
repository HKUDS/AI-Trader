// Offline OCR helper for macOS. Its output is a candidate transcription,
// not an independent semantic review or a Lean proof.
import Foundation
import Vision
import ImageIO
import CryptoKit

guard CommandLine.arguments.count == 2 else {
    fputs("usage: swift vision_ocr.swift page.png\n", stderr)
    exit(2)
}
let url = URL(fileURLWithPath: CommandLine.arguments[1])
let bytes = try Data(contentsOf: url)
let digest = SHA256.hash(data: bytes).map { String(format: "%02x", $0) }.joined()
let source = CGImageSourceCreateWithURL(url as CFURL, nil)!
let image = CGImageSourceCreateImageAtIndex(source, 0, nil)!
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["en-US"]
request.usesLanguageCorrection = false
request.revision = VNRecognizeTextRequestRevision3
request.minimumTextHeight = 0.004
let handler = VNImageRequestHandler(cgImage: image, options: [:])
try handler.perform([request])
let rows: [[String: Any]] = (request.results ?? []).compactMap { observation in
    guard let text = observation.topCandidates(1).first else { return nil }
    let b = observation.boundingBox
    return ["text": text.string, "confidence": text.confidence,
            "bbox_normalized_bottom_left": [b.minX, b.minY, b.maxX, b.maxY]]
}
let result: [String: Any] = ["engine": "Apple Vision", "revision": request.revision,
    "image_sha256": digest, "width": image.width, "height": image.height,
    "semantic_review": "pending", "lines": rows]
let data = try JSONSerialization.data(withJSONObject: result, options: [.sortedKeys])
FileHandle.standardOutput.write(data)
FileHandle.standardOutput.write(Data("\n".utf8))
