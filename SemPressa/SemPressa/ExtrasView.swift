import SwiftUI

struct ExtrasView: View {
    @EnvironmentObject var progress: Progress
    @State private var query = ""
    @State private var kind: Kind?
    @State private var expanded: Set<String> = []

    private struct Entry: Identifiable {
        let step: Step
        let chapter: Chapter
        var id: String { step.id }
    }

    private struct KindItem: Identifiable {
        let kind: Kind?
        var id: String { kind?.rawValue ?? "tudo" }
        var label: String { kind?.plural ?? "Tudo" }
    }

    private var matches: [Entry] {
        progress.guide.chapters.flatMap { c in c.steps.map { Entry(step: $0, chapter: c) } }.filter { e in
            let s = e.step
            guard s.kind != .missao, s.spoiler != true, kind == nil || s.kind == kind else { return false }
            let haystack = [s.title, s.text, s.onde, s.premio].compactMap { $0 }.joined(separator: " ")
            return query.isEmpty || haystack.localizedStandardContains(query)
        }
    }

    private func isVisible(_ e: Entry) -> Bool {
        progress.isOpen(e.chapter) || e.step.quando?.localizedCaseInsensitiveContains("qualquer cap") == true
    }

    var body: some View {
        let all = matches
        let visible = all.filter(isVisible)
        let hidden = all.count - visible.count

        NavigationStack {
            ScrollView {
                LazyVStack(alignment: .leading, spacing: 0) {
                    ChipRow(items: [KindItem(kind: nil)] + Kind.allCases.filter { $0 != .missao }.map { KindItem(kind: $0) },
                            label: \.label, isOn: { $0.kind == kind }) { kind = $0.kind }
                    ForEach(visible) { e in
                        StepRow(step: e.step, chapter: e.chapter, showChapter: true, expanded: $expanded)
                    }
                    .padding(.horizontal, 16)
                    if visible.isEmpty { Text("Nada encontrado.").foregroundStyle(Color.dim).padding(16) }
                    if hidden > 0 {
                        Text(hidden == 1 ? "Mais 1 extra escondido em capítulo que você ainda não abriu."
                                         : "Mais \(hidden) extras escondidos em capítulos que você ainda não abriu.")
                            .foregroundStyle(Color.dim).padding(16)
                    }
                }
                .padding(.bottom, 90)
            }
            .background(Color.ground)
            .navigationTitle("Extras")
            .searchable(text: $query, prompt: "Buscar lugar, prêmio ou nome")
            .undoToast()
        }
    }
}
