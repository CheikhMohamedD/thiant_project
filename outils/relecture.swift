// Lit des images avec le lecteur de texte de macOS. Sert de second avis, jamais de source.
import AppKit
import Vision

for chemin in CommandLine.arguments.dropFirst() {
    guard let image = NSImage(contentsOfFile: chemin)?.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        fatalError("Image illisible : \(chemin)")
    }
    let demande = VNRecognizeTextRequest()
    demande.recognitionLevel = .accurate
    demande.recognitionLanguages = ["ar-SA"]
    demande.usesLanguageCorrection = false
    try VNImageRequestHandler(cgImage: image).perform([demande])
    let morceaux = (demande.results ?? []).sorted { $0.boundingBox.minX > $1.boundingBox.minX }
    let texte = morceaux.compactMap { $0.topCandidates(1).first?.string }.joined(separator: " ")
    print("\((chemin as NSString).lastPathComponent)|\(texte)")
}
