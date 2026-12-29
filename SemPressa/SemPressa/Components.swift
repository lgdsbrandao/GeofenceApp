import SwiftUI

extension Font {
    static func display(_ size: CGFloat) -> Font { .system(size: size, weight: .black, design: .rounded) }
}

struct Pill: ButtonStyle {
    let background, foreground: Color

    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .fontWeight(.bold)
            .padding(.horizontal, 18)
            .frame(minHeight: 44)
            .foregroundStyle(foreground)
            .background(background, in: .rect(cornerRadius: 12))
            .opacity(configuration.isPressed ? 0.7 : 1)
    }
}

struct Hero: View {
    let title, subtitle: String
    let value: Double

    var body: some View {
        Color.clear
            .frame(height: 330)
            .overlay(alignment: .bottomTrailing) {
                Image("Hero").resizable().scaledToFill().frame(height: 330, alignment: .trailing).accessibilityHidden(true)
            }
            .clipped()
            .overlay(alignment: .bottomLeading) {
                VStack(alignment: .leading, spacing: 6) {
                    Text(title).font(.display(36)).foregroundStyle(.white)
                    Text(subtitle).font(.subheadline.weight(.semibold)).foregroundStyle(Color(hex: 0xFFE6DA))
                    ProgressView(value: value).tint(.aqua).scaleEffect(y: 1.8).padding(.top, 6)
                }
                .padding(16)
            }
    }
}

struct ChipRow<Item: Identifiable>: View {
    let items: [Item]
    let label: (Item) -> String
    let isOn: (Item) -> Bool
    let pick: (Item) -> Void

    var body: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                ForEach(items) { item in
                    Button(label(item)) { withAnimation(.snappy) { pick(item) } }
                        .font(.subheadline.weight(.semibold))
                        .padding(.horizontal, 16)
                        .frame(minHeight: 44)
                        .foregroundStyle(isOn(item) ? Color.ground : .dim)
                        .background(isOn(item) ? Color.ink : .card, in: .capsule)
                        .buttonStyle(.plain)
                        .accessibilityAddTraits(isOn(item) ? .isSelected : [])
                }
            }
            .padding(.horizontal, 16)
            .padding(.vertical, 14)
        }
    }
}

private struct UndoToast: ViewModifier {
    @EnvironmentObject var progress: Progress

    func body(content: Content) -> some View {
        content.overlay(alignment: .bottom) {
            if let undo = progress.undo {
                HStack {
                    Text(undo.text).lineLimit(2)
                    Spacer()
                    Button("Desfazer") { withAnimation { progress.revert() } }
                        .bold().foregroundStyle(Color(hex: 0xA3134A)).frame(minHeight: 44)
                }
                .foregroundStyle(Color.ground)
                .padding(.horizontal, 16).padding(.vertical, 6)
                .background(Color.ink, in: .rect(cornerRadius: 14))
                .padding(16)
                .transition(.move(edge: .bottom).combined(with: .opacity))
                .task(id: undo.text) {
                    try? await Task.sleep(for: .seconds(6))
                    if !Task.isCancelled { withAnimation { progress.undo = nil } }
                }
            }
        }
    }
}

extension View {
    func undoToast() -> some View { modifier(UndoToast()) }
}
