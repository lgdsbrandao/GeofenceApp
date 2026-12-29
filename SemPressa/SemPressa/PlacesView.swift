import SwiftUI
import UIKit

enum Layer: String, Codable, CaseIterable, Identifiable {
    case missao, extra, arma, carta

    var id: String { rawValue }
    var label: String {
        switch self {
        case .missao: "Missões"
        case .extra: "Extras"
        case .arma: "Armas raras"
        case .carta: "Cartas"
        }
    }
    var color: Color {
        switch self {
        case .missao: .ink
        case .extra: .peach
        case .arma: .hotPink
        case .carta: .aqua
        }
    }
}

/// Um pino do mapa. Os nomes curtos vêm de build_places.py.
struct Place: Codable, Identifiable, Hashable {
    let id: String
    let l: Layer
    let t: String
    let x, y: Double
    let p: Int
    let w, d, s, a, f, m: String?
    let c: Int?

    static func load() -> [Place] {
        let url = Bundle.main.url(forResource: "places", withExtension: "json")!
        return try! JSONDecoder().decode([Place].self, from: Data(contentsOf: url))
    }

    var photos: [Photo] {
        [f.map { Photo(label: "Lugar", file: $0) }, m.map { Photo(label: "Mapa do jogo", file: $0) }].compactMap { $0 }
    }
    var precision: String {
        switch p {
        case 0: "Marcador do jogo, posição medida."
        case 1: "No prédio ou local citado pelos guias."
        default: m == nil ? "Só a região é conhecida." : "O pino mostra só a região. O ponto certo está em \"Mapa do jogo\"."
        }
    }
}

struct Photo: Identifiable, Hashable {
    let label, file: String
    var id: String { file }
    var url: URL? { URL(string: "https://www.powerpyx.com/wp-content/uploads/")?.appending(path: file) }
}

/// Foto carregada dentro do app. Tocar abre em tela cheia.
struct PhotoCard: View {
    let photo: Photo
    @State private var full = false
    @State private var attempt = 0

    var body: some View {
        Color.black
            .aspectRatio(16 / 9, contentMode: .fit)
            .overlay {
                AsyncImage(url: photo.url) { phase in
                    if let image = phase.image {
                        Button { full = true } label: { image.resizable().scaledToFill() }
                            .buttonStyle(.plain)
                            .accessibilityLabel("Ampliar foto: \(photo.label)")
                    } else if phase.error != nil {
                        Button("A foto não carregou. Tentar de novo") { attempt += 1 }
                            .foregroundStyle(Color.aqua).frame(minHeight: 44)
                    } else {
                        ProgressView()
                    }
                }
                .id(attempt)
            }
            .clipShape(.rect(cornerRadius: 14))
            .fullScreenCover(isPresented: $full) { PhotoViewer(photo: photo) }
    }
}

private struct PhotoViewer: View {
    let photo: Photo
    @Environment(\.dismiss) private var dismiss
    @State private var zoomed = false

    var body: some View {
        GeometryReader { geo in
            ScrollView([.horizontal, .vertical], showsIndicators: false) {
                AsyncImage(url: photo.url) { $0.resizable().scaledToFit() } placeholder: { ProgressView() }
                    .frame(width: geo.size.width * (zoomed ? 2.5 : 1))
                    .frame(minHeight: geo.size.height)
                    .onTapGesture(count: 2) { withAnimation { zoomed.toggle() } }
            }
            .defaultScrollAnchor(.center)
        }
        .background(Color.black)
        .overlay(alignment: .topTrailing) {
            Button("Fechar") { dismiss() }
                .buttonStyle(Pill(background: .ink, foreground: .ground))
                .padding(16)
        }
    }
}

struct PlacesView: View {
    @EnvironmentObject var progress: Progress
    @State private var layers: Set<Layer> = [.missao, .arma, .carta]
    @State private var selected: Place?
    @State private var focus: Place?
    @State private var query = ""

    private var visible: [Place] {
        progress.places.filter { p in
            layers.contains(p.l) && progress.isVisible(p)
        }
    }

    private var matches: [Place] {
        visible.filter { p in
            [p.t, p.w, p.d, p.s].compactMap { $0 }.joined(separator: " ").localizedStandardContains(query)
        }
    }

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                ChipRow(items: Layer.allCases, label: \.label, isOn: { layers.contains($0) }) { l in
                    if layers.remove(l) == nil { layers.insert(l) }
                }
                MapCanvas(places: visible, done: progress.saved.done, focus: focus) { selected = $0 }
                    .overlay(alignment: .bottomLeading) {
                        Text("Mapa: YANIS, gtadb.org, CC BY 4.0")
                            .font(.caption2).padding(6).background(Color.ground.opacity(0.85))
                    }
                    .overlay {
                        if !query.isEmpty { results }
                    }
            }
            .background(Color.ground)
            .navigationTitle("Mapa")
            .navigationBarTitleDisplayMode(.inline)
            .searchable(text: $query, prompt: "Buscar missão, arma, carta ou bairro")
            .sheet(item: $selected) { place in
                PlaceSheet(place: place)
                    .environmentObject(progress)
                    .presentationDetents([.medium, .large])
                    .presentationBackground(Color.card)
            }
        }
        .onAppear(perform: openTarget)
        .onChange(of: progress.mapTarget) { openTarget() }
    }

    private var results: some View {
        List(matches) { p in
            Button {
                query = ""
                show(p)
            } label: {
                VStack(alignment: .leading) {
                    Text(p.t).fontWeight(.semibold)
                    Text([p.l.label, p.w].compactMap { $0 }.joined(separator: " · ")).font(.footnote).foregroundStyle(Color.dim)
                }
            }
            .listRowBackground(Color.card)
        }
        .scrollContentBackground(.hidden)
        .background(Color.ground)
    }

    private func openTarget() {
        guard let id = progress.mapTarget, let p = progress.placeByID[id] else { return }
        progress.mapTarget = nil
        show(p)
    }

    private func show(_ p: Place) {
        layers.insert(p.l)
        focus = p
        selected = p
    }
}

private struct PlaceSheet: View {
    @EnvironmentObject var progress: Progress
    let place: Place
    @State private var index = 0

    var body: some View {
        let isDone = progress.saved.done.contains(place.id)
        ScrollView {
            VStack(alignment: .leading, spacing: 12) {
                if place.photos.isEmpty {
                    Text("Ainda sem foto deste lugar.").foregroundStyle(Color.dim)
                } else {
                    PhotoCard(photo: place.photos[min(index, place.photos.count - 1)]).id(index)
                    if place.photos.count > 1 {
                        Picker("Foto", selection: $index) {
                            ForEach(place.photos.indices, id: \.self) { Text(place.photos[$0].label).tag($0) }
                        }
                        .pickerStyle(.segmented)
                    }
                }
                Text([place.l.label, place.s, place.w].compactMap { $0 }.joined(separator: " · "))
                    .font(.footnote.weight(.semibold)).foregroundStyle(place.l.color)
                Text(place.t).font(.display(26))
                if let d = place.d { Text(d) }
                if let a = place.a { Text(a).fontWeight(.semibold).foregroundStyle(Color.hotPink) }
                Text(place.precision).font(.subheadline).foregroundStyle(Color.dim)
                Button(isDone ? "Desmarcar" : "Feito") { withAnimation { progress.toggle(place) } }
                    .buttonStyle(Pill(background: .hotPink, foreground: .ground))
                if !place.photos.isEmpty {
                    Text("Foto: PowerPyx").font(.caption).foregroundStyle(Color.dim)
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(20)
        }
        .foregroundStyle(Color.ink)
    }
}

/// Mapa com zoom. Os pinos ficam fora da imagem para não crescerem junto com ela.
private struct MapCanvas: UIViewRepresentable {
    let places: [Place]
    let done: Set<String>
    let focus: Place?
    let pick: (Place) -> Void

    static let size = CGSize(width: 3456, height: 4864)

    func makeCoordinator() -> Coordinator { Coordinator() }

    func makeUIView(context: Context) -> CanvasScroll {
        let v = CanvasScroll()
        v.delegate = context.coordinator
        context.coordinator.view = v
        v.onLayout = { [weak c = context.coordinator] in c?.layoutPins() }
        return v
    }

    func updateUIView(_ v: CanvasScroll, context: Context) {
        let c = context.coordinator
        c.pick = pick
        c.update(places: places, done: done, selected: focus?.id)
        if let focus, c.focused != focus.id {
            c.focused = focus.id
            v.focus = CGPoint(x: focus.x * Self.size.width, y: focus.y * Self.size.height)
            v.setNeedsLayout()
        }
    }

    @MainActor
    final class Coordinator: NSObject, UIScrollViewDelegate {
        weak var view: CanvasScroll?
        var pick: (Place) -> Void = { _ in }
        var focused: String?
        private var pins: [String: (place: Place, button: UIButton)] = [:]

        func update(places: [Place], done: Set<String>, selected: String?) {
            guard let view else { return }
            let ids = Set(places.map(\.id))
            for (id, pin) in pins where !ids.contains(id) {
                pin.button.removeFromSuperview()
                pins[id] = nil
            }
            for p in places {
                let button = pins[p.id]?.button ?? make(p, in: view)
                let dot = button.viewWithTag(1)!
                dot.backgroundColor = done.contains(p.id) ? .gray : UIColor(p.l.color)
                dot.alpha = p.p == 2 && p.id != selected ? 0.75 : 1
                dot.layer.borderColor = p.id == selected ? UIColor.white.cgColor : UIColor(Color.ground).cgColor
                dot.transform = p.id == selected ? CGAffineTransform(scaleX: 1.5, y: 1.5) : .identity
                button.accessibilityValue = done.contains(p.id) ? "feito" : nil
                if p.id == selected { view.bringSubviewToFront(button) }
            }
            layoutPins()
        }

        private func make(_ p: Place, in view: UIScrollView) -> UIButton {
            let b = UIButton(frame: CGRect(x: 0, y: 0, width: 36, height: 36))
            let dot = UIView(frame: CGRect(x: 8, y: 8, width: 20, height: 20))
            dot.tag = 1
            dot.isUserInteractionEnabled = false
            dot.layer.cornerRadius = p.l == .missao ? 6 : 10
            dot.layer.borderWidth = 2
            b.addSubview(dot)
            b.accessibilityLabel = p.t
            b.addAction(UIAction { [weak self] _ in self?.pick(p) }, for: .touchUpInside)
            view.addSubview(b)
            pins[p.id] = (p, b)
            return b
        }

        func layoutPins() {
            guard let view else { return }
            let z = view.zoomScale
            for (_, pin) in pins {
                pin.button.center = CGPoint(x: pin.place.x * MapCanvas.size.width * z, y: pin.place.y * MapCanvas.size.height * z)
            }
        }

        func viewForZooming(in scrollView: UIScrollView) -> UIView? { view?.board }
        func scrollViewDidZoom(_ scrollView: UIScrollView) { layoutPins() }
    }
}

private final class CanvasScroll: UIScrollView {
    let board = UIView(frame: CGRect(origin: .zero, size: MapCanvas.size))
    var focus: CGPoint?
    var onLayout: () -> Void = {}
    private var ready = false

    init() {
        super.init(frame: .zero)
        backgroundColor = UIColor(Color(hex: 0x2B67A8))
        contentInsetAdjustmentBehavior = .never
        showsVerticalScrollIndicator = false
        showsHorizontalScrollIndicator = false
        let w = MapCanvas.size.width / 2, h = MapCanvas.size.height / 3
        for row in 0..<3 {
            for col in 0..<2 {
                let tile = UIImageView(frame: CGRect(x: CGFloat(col) * w, y: CGFloat(row) * h, width: w, height: h))
                if let path = Bundle.main.path(forResource: "\(row)\(col)", ofType: "webp") { tile.image = UIImage(contentsOfFile: path) }
                board.addSubview(tile)
            }
        }
        addSubview(board)
        contentSize = MapCanvas.size
        maximumZoomScale = 2
    }

    required init?(coder: NSCoder) { fatalError("não usado") }

    override func layoutSubviews() {
        super.layoutSubviews()
        guard bounds.width > 0, bounds.height > 0 else { return }
        if !ready {
            ready = true
            minimumZoomScale = min(bounds.width / MapCanvas.size.width, bounds.height / MapCanvas.size.height)
            zoomScale = max(bounds.width / MapCanvas.size.width, bounds.height / MapCanvas.size.height)
            onLayout()
        }
        if let f = focus {
            focus = nil
            zoomScale = 0.8
            // Um pouco acima do centro, porque a ficha cobre a metade de baixo.
            let x = f.x * zoomScale - bounds.width / 2, y = f.y * zoomScale - bounds.height * 0.28
            contentOffset = CGPoint(x: min(max(x, 0), max(contentSize.width - bounds.width, 0)),
                                    y: min(max(y, 0), max(contentSize.height - bounds.height, 0)))
            onLayout()
        }
    }
}
