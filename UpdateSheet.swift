import SwiftUI
struct UpdateSheet: View {
 @ObservedObject var updater: LauncherUpdater
 var body: some View { Text("请先恢复原版，再检查更新。") }
}
