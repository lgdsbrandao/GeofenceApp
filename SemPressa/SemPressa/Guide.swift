import SwiftUI

enum Kind: String, Codable, CaseIterable {
    case missao, opcional, segredo, item, passeio, dica

    var label: String {
        switch self {
        case .missao: "Missão"
        case .opcional: "Missão paralela"
        case .segredo: "Segredo"
        case .item: "Item"
        case .passeio: "Passeio"
        case .dica: "Dica"
        }
    }

    var plural: String {
        switch self {
        case .missao: "Missões"
        case .opcional: "Paralelas"
        case .segredo: "Segredos"
        case .item: "Itens"
        case .passeio: "Passeios"
        case .dica: "Dicas"
        }
    }

    var color: Color {
        switch self {
        case .missao: .ink
        case .opcional: .peach
        case .segredo: Color(hex: 0xC79BFF)
        case .item: .hotPink
        case .passeio: .aqua
        case .dica: Color(hex: 0xFFE06E)
        }
    }
}

struct Step: Codable, Identifiable, Hashable {
    let id: String
    let kind: Kind
    let title: String
    let text, onde, quando, quem, premio, prazo, duvida: String?
    let spoiler: Bool?
}

struct Chapter: Codable, Identifiable {
    let n: Int
    let title, lugar: String
    let steps: [Step]

    var id: Int { n }
    var missions: [Step] { steps.filter { $0.kind == .missao } }
    var isPostGame: Bool { missions.isEmpty }
    var shortName: String { isPostGame ? "Pós-jogo" : "Capítulo \(n)" }
}

struct Goal: Codable, Identifiable {
    let id, name: String
    let need, inc: Int
    let total: Int?
    let tip: String?
    let money: Bool?

    func format(_ v: Int) -> String {
        let n = v.formatted(.number.locale(Locale(identifier: "pt_BR")))
        return money == true ? "US$ \(n)" : n
    }
}

struct GoalGroup: Codable, Identifiable {
    let title: String
    let goals: [Goal]
    var id: String { title }
}

struct Guide: Codable {
    let updated: String
    let chapters: [Chapter]
    let groups: [GoalGroup]
    let sources: [[String]]

    static func load() -> Guide {
        // O arquivo vai dentro do app e é validado por build_guide.py.
        let url = Bundle.main.url(forResource: "guide", withExtension: "json")!
        return try! JSONDecoder().decode(Guide.self, from: Data(contentsOf: url))
    }
}

/// Progresso do jogador. Fica só no aparelho.
@MainActor
final class Progress: ObservableObject {
    struct Saved: Codable, Equatable {
        var done: Set<String> = []
        var skipped: Set<String> = []
        var opened: Set<Int> = []
        var counts: [String: Int] = [:]
    }

    let guide = Guide.load()
    let places = Place.load()
    let placeByID: [String: Place]
    /// Pino que o mapa deve abrir quando aparecer.
    @Published var mapTarget: String? = ProcessInfo.processInfo.environment["START_PLACE"]
    @Published private(set) var saved: Saved { didSet { persist() } }
    @Published var undo: (text: String, state: Saved)?

    private let key = "progress.v1"
    private let defaults: UserDefaults
    private let titles: [String: String]

    init(defaults: UserDefaults = .standard) {
        self.defaults = defaults
        placeByID = Dictionary(uniqueKeysWithValues: places.map { ($0.id, $0) })
        saved = defaults.data(forKey: key).flatMap { try? JSONDecoder().decode(Saved.self, from: $0) } ?? Saved()
        titles = Dictionary(uniqueKeysWithValues: guide.chapters.flatMap(\.steps).map { ($0.id, $0.title) })
    }

    private func persist() {
        if let data = try? JSONEncoder().encode(saved) { defaults.set(data, forKey: key) }
    }

    func title(_ id: String) -> String { titles[id] ?? id }
    func isDone(_ s: Step) -> Bool { saved.done.contains(s.id) }

    func isFinished(_ c: Chapter) -> Bool { !c.isPostGame && c.missions.allSatisfy(isDone) }
    var current: Chapter { guide.chapters.first { !isFinished($0) } ?? guide.chapters.last! }
    func isOpen(_ c: Chapter) -> Bool { c.n <= current.n || saved.opened.contains(c.n) }
    func next(in c: Chapter) -> Step? { c.steps.first { !isDone($0) && !saved.skipped.contains($0.id) } }
    func pending(before mission: Step, in c: Chapter) -> [Step] {
        c.steps.filter { $0.prazo == mission.id && !isDone($0) }
    }

    func toggle(_ s: Step) {
        let before = saved
        if saved.done.remove(s.id) == nil {
            saved.done.insert(s.id)
            undo = ("Feito: \(s.title)", before)
        }
    }

    func toggle(_ p: Place) {
        let before = saved
        if saved.done.remove(p.id) == nil {
            saved.done.insert(p.id)
            undo = ("Feito: \(p.t)", before)
        }
    }

    /// Missões e extras de capítulos fechados ficam fora do mapa.
    func isVisible(_ p: Place) -> Bool {
        guard let n = p.c, let chapter = guide.chapters.first(where: { $0.n == n }) else { return true }
        return isOpen(chapter)
    }

    func skip(_ s: Step) {
        let before = saved
        saved.skipped.insert(s.id)
        undo = ("Fica na lista para depois", before)
    }

    func markMissions(upTo s: Step) {
        let before = saved
        for m in guide.chapters.flatMap(\.missions) {
            saved.done.insert(m.id)
            if m.id == s.id { break }
        }
        let n = saved.done.count - before.done.count
        undo = (n == 1 ? "1 missão marcada" : "\(n) missões marcadas", before)
    }

    func open(_ c: Chapter) { saved.opened.insert(c.n) }

    func revert() {
        if let undo { saved = undo.state }
        undo = nil
    }

    func count(_ g: Goal) -> Int { saved.counts[g.id] ?? 0 }
    func setCount(_ g: Goal, _ v: Int) { saved.counts[g.id] = min(max(v, 0), g.total ?? 10_000_000) }
}

extension Color {
    init(hex: UInt32) {
        self.init(red: Double(hex >> 16 & 255) / 255, green: Double(hex >> 8 & 255) / 255, blue: Double(hex & 255) / 255)
    }
    static let ground = Color(hex: 0x1C0F24)
    static let card = Color(hex: 0x2A1833)
    static let hairline = Color(hex: 0x472C50)
    static let ink = Color(hex: 0xFFF3EA)
    static let dim = Color(hex: 0xCDB4C6)
    static let hotPink = Color(hex: 0xFF6B93)
    static let peach = Color(hex: 0xFFB27A)
    static let aqua = Color(hex: 0x4FE3D2)
    static let wine = Color(hex: 0x3A1420)
}
