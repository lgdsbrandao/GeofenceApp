import SwiftUI

struct RouteView: View {
    enum Filter: String, CaseIterable {
        case tudo = "Tudo", missoes = "Só missões", extras = "Só extras", falta = "O que falta", prazo = "Com prazo"
    }

    @EnvironmentObject var progress: Progress
    @State private var picked: Int?
    @State private var filter = Filter.tudo
    @State private var expanded: Set<String> = []

    private var chapter: Chapter {
        progress.guide.chapters.first { $0.n == picked } ?? progress.current
    }

    private var steps: [Step] {
        chapter.steps.filter {
            switch filter {
            case .tudo: true
            case .missoes: $0.kind == .missao
            case .extras: $0.kind != .missao
            case .falta: !progress.isDone($0)
            case .prazo: $0.prazo != nil
            }
        }
    }

    var body: some View {
        let c = chapter
        let isOpen = progress.isOpen(c)
        let done = c.steps.filter(progress.isDone).count

        ScrollViewReader { proxy in
            ScrollView {
                LazyVStack(alignment: .leading, spacing: 0) {
                    Hero(title: isOpen ? c.title : c.shortName,
                         subtitle: isOpen ? "\(c.shortName) · \(c.lugar) · \(done) de \(c.steps.count) feitos" : "Fechado para evitar spoiler",
                         value: Double(done) / Double(c.steps.count))
                    ChipRow(items: progress.guide.chapters, label: \.shortName, isOn: { $0.n == c.n }) { picked = $0.n }
                    if isOpen {
                        if let next = progress.next(in: c) { NextCard(step: next).padding(.horizontal, 16) }
                        ChipRow(items: Filter.allCases.map { FilterItem(filter: $0) }, label: \.filter.rawValue,
                                isOn: { $0.filter == filter }) { filter = $0.filter }
                        ForEach(steps) { step in
                            StepRow(step: step, chapter: c, showChapter: false, expanded: $expanded) { target in
                                filter = .tudo
                                expanded.insert(target)
                                Task { @MainActor in withAnimation { proxy.scrollTo(target, anchor: .center) } }
                            }
                            .id(step.id)
                        }
                        .padding(.horizontal, 16)
                        if steps.isEmpty {
                            Text("Nada aqui com esse filtro.").foregroundStyle(Color.dim).padding(16)
                        }
                    } else {
                        locked(c)
                    }
                }
                .padding(.bottom, 90)
            }
            .ignoresSafeArea(edges: .top)
            .background(Color.ground)
            .undoToast()
            .onChange(of: progress.current.n) { old, new in
                // Terminou o capítulo: segue para o próximo.
                if new > old { picked = nil }
            }
        }
    }

    private func locked(_ c: Chapter) -> some View {
        VStack(spacing: 14) {
            Text("Você ainda não chegou aqui").font(.display(26)).multilineTextAlignment(.center)
            Text("Este capítulo abre sozinho quando você marcar todas as missões do capítulo \(c.n - 1). Abrir agora mostra nomes de missões e personagens.")
                .foregroundStyle(Color.dim).multilineTextAlignment(.center)
            Button("Abrir mesmo assim") { progress.open(c) }
                .buttonStyle(Pill(background: .hotPink, foreground: .ground))
        }
        .frame(maxWidth: .infinity)
        .padding(24)
        .background(Color.card, in: .rect(cornerRadius: 22))
        .padding(16)
    }

    private struct FilterItem: Identifiable {
        let filter: Filter
        var id: String { filter.rawValue }
    }
}

struct NextCard: View {
    @EnvironmentObject var progress: Progress
    let step: Step

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(step.kind == .missao ? "Próxima missão" : "Próxima parada: \(step.kind.label.lowercased())").font(.subheadline)
            Text(step.title).font(.display(26))
            if let text = step.text, step.spoiler != true { Text(text) }
            if let onde = step.onde { Label(onde, systemImage: "mappin.and.ellipse").bold() }
            // Empilha se o texto grande não couber lado a lado.
            ViewThatFits(in: .horizontal) {
                HStack { buttons }
                VStack(alignment: .leading) { buttons }
            }
            .padding(.top, 8)
        }
        .foregroundStyle(Color.wine)
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(20)
        .background(Color.peach, in: .rect(cornerRadius: 22))
    }

    @ViewBuilder private var buttons: some View {
        Button("Feito") { withAnimation { progress.toggle(step) } }
            .buttonStyle(Pill(background: .wine, foreground: .white))
        if step.kind != .missao {
            Button("Deixar para depois") { withAnimation { progress.skip(step) } }
                .buttonStyle(Pill(background: .wine.opacity(0.14), foreground: .wine))
        }
    }
}

struct StepRow: View {
    @EnvironmentObject var progress: Progress
    let step: Step
    let chapter: Chapter
    let showChapter: Bool
    @Binding var expanded: Set<String>
    var jump: (String) -> Void = { _ in }
    @State private var showSpoiler = false

    private var isDone: Bool { progress.isDone(step) }
    private var isExpanded: Bool { expanded.contains(step.id) }

    private var meta: String {
        var s = step.kind.label
        if step.kind == .missao, let i = chapter.missions.firstIndex(of: step) { s += " \(i + 1)" }
        if showChapter { s += chapter.isPostGame ? ", pós-jogo" : ", capítulo \(chapter.n)" }
        return s
    }

    var body: some View {
        let pending = step.kind == .missao && !isDone ? progress.pending(before: step, in: chapter) : []

        HStack(alignment: .top, spacing: 4) {
            Button { withAnimation { progress.toggle(step) } } label: {
                let shape = RoundedRectangle(cornerRadius: step.kind == .missao ? 8 : 13)
                shape.fill(isDone ? step.kind.color : .ground)
                    .overlay(shape.strokeBorder(step.kind.color, lineWidth: 2))
                    .overlay { if isDone { Image(systemName: "checkmark").font(.caption.bold()).foregroundStyle(Color.ground) } }
                    .frame(width: 26, height: 26)
                    .frame(width: 44, height: 44)
                    .contentShape(.rect)
            }
            .buttonStyle(.plain)
            .accessibilityLabel(step.title)
            .accessibilityValue(isDone ? "feito" : "não feito")

            VStack(alignment: .leading, spacing: 10) {
                Button {
                    withAnimation(.snappy) { if expanded.remove(step.id) == nil { expanded.insert(step.id) } }
                } label: {
                    VStack(alignment: .leading, spacing: 2) {
                        Text(step.title).font(.body.weight(.semibold))
                            .strikethrough(isDone).foregroundStyle(isDone ? Color.dim : .ink)
                        HStack(spacing: 6) {
                            Text(meta).foregroundStyle(step.kind == .missao ? Color.dim : step.kind.color)
                            if step.prazo != nil && !isDone { Text("tem prazo").foregroundStyle(Color.hotPink) }
                        }
                        .font(.footnote.weight(.semibold))
                    }
                    .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                    .contentShape(.rect)
                }
                .buttonStyle(.plain)
                .accessibilityHint(isExpanded ? "Fechar detalhes" : "Abrir detalhes")

                if isExpanded { details }
                if !pending.isEmpty { warning(pending) }
            }
        }
        .padding(.vertical, 6)
        .background(alignment: .leading) {
            Rectangle().fill(Color.hairline).frame(width: 2).padding(.leading, 21)
        }
    }

    private var facts: [(String, String)] {
        [("Onde", step.onde), ("Quando", step.quando), ("Quem", step.quem), ("Prêmio", step.premio),
         ("Faça antes de", step.prazo.map(progress.title))].compactMap { k, v in v.map { (k, $0) } }
    }

    private var details: some View {
        VStack(alignment: .leading, spacing: 10) {
            if step.spoiler == true && !showSpoiler {
                Button("Toque para ver. É spoiler do final.") { showSpoiler = true }.foregroundStyle(Color.aqua)
            } else if let text = step.text {
                Text(text)
            } else if step.kind == .missao {
                Text("Missão da história. Sem spoiler do que acontece.")
            }
            ForEach(facts, id: \.0) { fact in
                VStack(alignment: .leading, spacing: 1) {
                    Text(fact.0).font(.footnote).foregroundStyle(Color.dim)
                    Text(fact.1).fontWeight(.medium)
                }
            }
            if let duvida = step.duvida {
                Text("Fontes divergem: \(duvida)").font(.subheadline).foregroundStyle(Color.dim)
            }
            if let place = progress.placeByID[step.id] {
                if step.spoiler != true, let photo = place.photos.first { PhotoCard(photo: photo) }
                Button("Ver no mapa") { progress.mapTarget = place.id }
                    .font(.subheadline.weight(.semibold)).foregroundStyle(Color.aqua)
                    .frame(minHeight: 44)
            }
            if step.kind == .missao && !isDone {
                Button("Já passei daqui: marcar as missões até esta") { withAnimation { progress.markMissions(upTo: step) } }
                    .font(.subheadline.weight(.semibold)).foregroundStyle(Color.aqua)
                    .frame(minHeight: 44)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(16)
        .background(Color.card, in: .rect(cornerRadius: 16))
    }

    private func warning(_ items: [Step]) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(items.count == 1 ? "Falta 1 coisa com prazo nesta missão" : "Faltam \(items.count) coisas com prazo nesta missão").bold()
            ForEach(items) { item in
                Button { jump(item.id) } label: {
                    Text(item.title).underline().frame(maxWidth: .infinity, minHeight: 36, alignment: .leading)
                }
                .buttonStyle(.plain)
            }
        }
        .padding(16)
        .background(Color(hex: 0x5A1533), in: .rect(cornerRadius: 16))
    }
}
