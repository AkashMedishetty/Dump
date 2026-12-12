// OCR via Apple's Vision framework.
//
// Used to read the organisers' oration flyers, which arrived as five JPEGs with
// no accompanying text. Vision is built into macOS, so this needs no Homebrew
// package and no network - which matters, because the alternative was installing
// Tesseract to read five images once.
//
// `.accurate` with language correction on, because the content is proper nouns:
// surgeon names, honorifics and oration titles, where a fast pass guesses badly.
//
// Usage: swift scripts/ocr.swift <image> [<image> ...]

import Foundation
import Vision
import AppKit

for path in CommandLine.arguments.dropFirst() {
    guard let image = NSImage(contentsOfFile: path),
          let data = image.tiffRepresentation,
          let bitmap = NSBitmapImageRep(data: data),
          let cgImage = bitmap.cgImage
    else {
        FileHandle.standardError.write("could not read \(path)\n".data(using: .utf8)!)
        continue
    }

    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.usesLanguageCorrection = true

    let handler = VNImageRequestHandler(cgImage: cgImage, options: [:])
    do {
        try handler.perform([request])
    } catch {
        FileHandle.standardError.write("OCR failed on \(path): \(error)\n".data(using: .utf8)!)
        continue
    }

    print("========== \((path as NSString).lastPathComponent)")
    guard let observations = request.results else { continue }

    // Sorted top-to-bottom. Vision returns observations in confidence order, and
    // for a flyer the reading order is what carries the meaning - which name
    // belongs to which oration depends entirely on vertical position.
    for observation in observations.sorted(by: { $0.boundingBox.maxY > $1.boundingBox.maxY }) {
        if let candidate = observation.topCandidates(1).first {
            print(candidate.string)
        }
    }
    print("")
}
