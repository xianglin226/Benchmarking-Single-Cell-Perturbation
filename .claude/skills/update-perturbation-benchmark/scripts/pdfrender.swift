// Usage:
//   swift pdfrender.swift find <pdf> <regex>            -> pages (1-based) whose text matches
//   swift pdfrender.swift render <pdf> <page> <out.png> [scale] [x0 y0 x1 y1]
//      crop box is in fractions of the page (0..1, origin top-left)
import Foundation
import PDFKit
import AppKit

let a = CommandLine.arguments
guard a.count >= 3, let doc = PDFDocument(url: URL(fileURLWithPath: a[2])) else {
    print("cannot open pdf"); exit(1)
}
if a[1] == "find" {
    let re = try! NSRegularExpression(pattern: a[3], options: [.caseInsensitive])
    for i in 0..<doc.pageCount {
        let s = doc.page(at: i)?.string ?? ""
        let n = re.numberOfMatches(in: s, range: NSRange(s.startIndex..., in: s))
        if n > 0 { print("page \(i + 1): \(n) match(es)") }
    }
    print("pages: \(doc.pageCount)")
    exit(0)
}
let pageNo = Int(a[3])! - 1
let out = a[4]
let scale = a.count > 5 ? CGFloat(Double(a[5])!) : 3.0
guard let page = doc.page(at: pageNo) else { print("no page"); exit(1) }
let box = page.bounds(for: .mediaBox)
var crop = CGRect(x: 0, y: 0, width: 1, height: 1)
if a.count > 9 {
    let x0 = CGFloat(Double(a[6])!), y0 = CGFloat(Double(a[7])!), x1 = CGFloat(Double(a[8])!), y1 = CGFloat(Double(a[9])!)
    crop = CGRect(x: x0, y: y0, width: x1 - x0, height: y1 - y0)
}
let W = Int(box.width * scale * crop.width), H = Int(box.height * scale * crop.height)
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: W, pixelsHigh: H, bitsPerSample: 8,
                           samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                           colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.saveGraphicsState()
let ctx = NSGraphicsContext(bitmapImageRep: rep)!
NSGraphicsContext.current = ctx
let cg = ctx.cgContext
cg.setFillColor(NSColor.white.cgColor)
cg.fill(CGRect(x: 0, y: 0, width: W, height: H))
// PDF origin is bottom-left; crop fractions are top-left based.
cg.scaleBy(x: scale, y: scale)
cg.translateBy(x: -box.width * crop.minX - box.minX, y: -box.height * (1 - crop.maxY) - box.minY)
page.draw(with: .mediaBox, to: cg)
NSGraphicsContext.restoreGraphicsState()
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: out))
print("wrote \(out) \(W)x\(H)")
