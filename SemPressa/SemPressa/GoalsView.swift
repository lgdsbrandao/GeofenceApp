import SwiftUI

struct GoalsView: View {
    @EnvironmentObject var progress: Progress
    @FocusState private var editing: Bool

    var body: some View {
        NavigationStack {
            List {
                Group {
                    Section {
                        Text("A história vale metade dos 100%. O jogo tem 35 linhas. Aqui estão as 28, além da história, que os guias confirmam com número. O resto aparece no jogo em Progress, Stats, 100% Completion.")
                            .font(.subheadline).foregroundStyle(Color.dim)
                    }
                    ForEach(progress.guide.groups) { group in
                        Section(group.title) {
                            ForEach(group.goals) { GoalRow(goal: $0, editing: $editing) }
                        }
                    }
                    Section("De onde veio") {
                        Text("Guia de fã, sem ligação com a Rockstar. O conteúdo foi montado a partir de resumos de busca destes guias em 29/12/2026. A ordem das paradas é sugestão. Só os prazos são do jogo.")
                            .font(.subheadline).foregroundStyle(Color.dim)
                        ForEach(progress.guide.sources, id: \.self) { s in
                            if s.count == 2, let url = URL(string: s[1]) { Link(s[0], destination: url) }
                        }
                    }
                }
                .listRowBackground(Color.card)
            }
            .scrollContentBackground(.hidden)
            .background(Color.ground)
            .navigationTitle("Rumo aos 100%")
            .toolbar {
                ToolbarItemGroup(placement: .keyboard) {
                    Spacer()
                    Button("Pronto") { editing = false }
                }
            }
        }
    }
}

private struct GoalRow: View {
    @EnvironmentObject var progress: Progress
    let goal: Goal
    var editing: FocusState<Bool>.Binding

    var body: some View {
        let value = progress.count(goal)
        let binding = Binding(get: { progress.count(goal) }, set: { progress.setCount(goal, $0) })

        VStack(alignment: .leading, spacing: 8) {
            HStack {
                VStack(alignment: .leading, spacing: 2) {
                    Text(goal.name).fontWeight(.semibold)
                    Text(target(done: value >= goal.need)).font(.footnote).foregroundStyle(Color.dim)
                }
                Spacer()
                TextField("0", value: binding, format: .number.grouping(.never))
                    .keyboardType(.numberPad)
                    .focused(editing)
                    .multilineTextAlignment(.trailing)
                    .monospacedDigit()
                    .frame(width: 76)
                    .accessibilityLabel(goal.name)
                Stepper(goal.name, value: binding, in: 0...(goal.total ?? 10_000_000), step: goal.inc).labelsHidden()
            }
            ProgressView(value: min(1, Double(value) / Double(goal.need)))
                .tint(value >= goal.need ? .peach : .aqua)
            if let tip = goal.tip { Text(tip).font(.footnote).foregroundStyle(Color.dim) }
        }
        .padding(.vertical, 4)
    }

    private func target(done: Bool) -> String {
        var s = (done ? "Feito. " : "") + "Precisa de \(goal.format(goal.need))"
        if let total = goal.total, total != goal.need { s += " de \(goal.format(total))" }
        return s
    }
}
