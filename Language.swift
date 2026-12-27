import Foundation
enum BILanguage {
    static let table: [String:String] = {
        let file = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent("Library/Application Support/Blockintosh-Languages/zh-Hans.json")
        guard let data = try? Data(contentsOf: file), data.count < 2_000_000,
              let values = try? JSONDecoder().decode([String:String].self, from: data) else { return [:] }
        return values
    }()
}
func biText(_ english: String) -> String { BILanguage.table[english] ?? english }
