import Foundation
import Vision

guard CommandLine.arguments.count == 2 else { fatalError("Expected one local source image path") }
let input = URL(fileURLWithPath: CommandLine.arguments[1])
let request = VNDetectBarcodesRequest()
request.symbologies = [.qr]
try VNImageRequestHandler(url: input).perform([request])
let rows = (request.results ?? []).map { observation in
    ["payload": observation.payloadStringValue ?? "",
     "symbology": observation.symbology.rawValue,
     "bbox": NSStringFromRect(observation.boundingBox)]
}
let data = try JSONSerialization.data(withJSONObject: rows, options: [.prettyPrinted, .sortedKeys])
print(String(data: data, encoding: .utf8)!)
