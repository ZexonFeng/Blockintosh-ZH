import SwiftUI
@MainActor final class LauncherUpdater: ObservableObject {
 static let shared = LauncherUpdater()
 let availableVersion: String? = nil
 let canCheck = false
 let isInstalling = false
 let isPresented = false
 func check() {}
 func updateSheetDidDismiss() {}
}
struct CheckForUpdatesButton: View {
 var body: some View { Button("恢复原版后可检查更新") {}.disabled(true) }
}
