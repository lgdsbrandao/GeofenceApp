import SwiftUI

@main
struct SemPressaApp: App {
    @StateObject private var progress = Progress()
    @State private var tab = ProcessInfo.processInfo.environment["START_TAB"] ?? "rota"

    var body: some Scene {
        WindowGroup {
            TabView(selection: $tab) {
                RouteView().tabItem { Label("Rota", systemImage: "list.bullet") }.tag("rota")
                PlacesView().tabItem { Label("Mapa", systemImage: "mappin.and.ellipse") }.tag("mapa")
                ExtrasView().tabItem { Label("Extras", systemImage: "sparkles") }.tag("extras")
                GoalsView().tabItem { Label("100%", systemImage: "trophy.fill") }.tag("cem")
            }
            .environmentObject(progress)
            .onChange(of: progress.mapTarget) { _, target in if target != nil { tab = "mapa" } }
            .tint(.hotPink)
            .preferredColorScheme(.dark)
            .sensoryFeedback(.success, trigger: progress.saved.done.count)
        }
    }
}
