import random
import re
import streamlit as st

st.set_page_config(
    page_title="FSM Simulator — DFA dan NFA",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Styling kompak (no-scroll), sejajar, rapi, dan responsif di layar HP
st.markdown(
    """
<style>
    .block-container {
        padding-top: 0.9rem;
        padding-bottom: 1rem;
        padding-left: 1.5rem;
        padding-right: 1.5rem;
        max-width: 1480px;
    }
    .app-banner {
        background: #0f172a;
        color: #f8fafc;
        padding: 0.9rem 1.35rem;
        border-radius: 8px;
        border-left: 5px solid #2563eb;
        margin-bottom: 0.85rem;
    }
    .app-banner h1 {
        margin: 0;
        font-size: 1.45rem;
        font-weight: 700;
        color: #ffffff;
        line-height: 1.25;
    }
    .app-banner p {
        margin: 0.25rem 0 0 0;
        font-size: 0.86rem;
        color: #cbd5e1;
        line-height: 1.35;
    }
    .step-badge {
        display: inline-block;
        background: #2563eb;
        color: white;
        font-weight: 700;
        font-size: 0.72rem;
        padding: 2px 7px;
        border-radius: 4px;
        margin-right: 6px;
        vertical-align: middle;
    }
    .section-desc {
        font-size: 0.79rem;
        color: #475569;
        margin-top: -0.25rem;
        margin-bottom: 0.65rem;
        line-height: 1.35;
    }
    .rule-box {
        background: #eff6ff;
        border: 1px solid #bfdbfe;
        border-radius: 6px;
        padding: 0.5rem 0.7rem;
        font-size: 0.8rem;
        color: #1e3a8a;
        margin-bottom: 0.5rem;
        line-height: 1.35;
    }
    .input-field-label {
        font-size: 0.8rem;
        font-weight: 600;
        color: #0f172a;
        margin-bottom: 0.2rem;
    }
    .quick-btn-label {
        font-size: 0.78rem;
        font-weight: 600;
        color: #334155;
        margin-top: 0.2rem;
        margin-bottom: 0.3rem;
    }
    .info-grid {
        display: grid;
        grid-template-columns: 1.35fr 0.85fr 0.8fr;
        gap: 0.5rem;
        margin-bottom: 0.55rem;
    }
    .info-card {
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        border-radius: 6px;
        padding: 0.45rem 0.65rem;
    }
    .info-label {
        font-size: 0.72rem;
        font-weight: 600;
        color: #64748b;
        margin-bottom: 2px;
    }
    .info-val {
        font-size: 0.94rem;
        font-weight: 700;
        color: #0f172a;
        white-space: nowrap;
    }
    .result-box {
        padding: 0.6rem 0.8rem;
        border-radius: 6px;
        text-align: center;
        font-weight: 700;
        font-size: 0.9rem;
        margin-bottom: 0.55rem;
    }
    .res-accepted {
        background-color: #dcfce7;
        border: 2px solid #16a34a;
        color: #14532d;
    }
    .res-rejected {
        background-color: #fee2e2;
        border: 2px solid #dc2626;
        color: #7f1d1d;
    }
    .res-running {
        background-color: #fef9c3;
        border: 2px solid #eab308;
        color: #713f12;
    }
    .legend-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 0.45rem 1rem;
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        border-radius: 6px;
        padding: 0.6rem 0.85rem;
        font-size: 0.8rem;
        color: #1e293b;
        margin-top: 0.55rem;
    }
    .legend-item {
        display: flex;
        align-items: center;
        gap: 7px;
        white-space: nowrap;
    }
    .arrow-icon {
        display: inline-block;
        font-weight: 800;
        color: #0f172a;
        font-size: 0.95rem;
        width: 16px;
        text-align: center;
        flex-shrink: 0;
    }
    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.85rem;
            padding-right: 0.85rem;
        }
        .info-grid {
            grid-template-columns: 1fr;
        }
        .info-val {
            white-space: normal;
        }
        .legend-grid {
            grid-template-columns: 1fr;
            gap: 0.4rem;
        }
        .legend-item {
            white-space: normal;
        }
    }
</style>
""",
    unsafe_allow_html=True,
)

# Preset contoh mesin DFA dan NFA
PRESET_DFA = """#states
q0
q1
q2
#initial
q0
#accepting
q2
#alphabet
0
1
#transitions
q0:0>q1
q0:1>q0
q1:0>q1
q1:1>q2
q2:0>q2
q2:1>q2"""

PRESET_NFA = """#states
q0
q1
q2
#initial
q0
#accepting
q2
#alphabet
a
b
#transitions
q0:a>q0,q1
q0:b>q0
q1:b>q2"""


def parse_fsm(raw_text: str) -> dict:
    """Memvalidasi dan mengubah input teks formal 5 tupel menjadi struktur data mesin."""
    sections = {"states": [], "initial": [], "accepting": [], "alphabet": [], "transitions": []}
    current_sec = None

    for raw_line in raw_text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("//"):
            continue
        if line.startswith("#"):
            sec = line[1:].lower()
            if sec not in sections:
                raise ValueError(
                    f"Header '{line}' tidak dikenali. "
                    "Gunakan #states, #initial, #accepting, #alphabet, #transitions."
                )
            current_sec = sec
        else:
            if not current_sec:
                raise ValueError(f"Baris '{line}' berada di luar header bagian.")
            sections[current_sec].append(line)

    if not sections["states"]:
        raise ValueError("Himpunan state (#states) tidak boleh kosong.")
    if len(sections["initial"]) != 1:
        raise ValueError("State awal (#initial) harus tepat 1 state.")

    states = list(dict.fromkeys(sections["states"]))
    initial = sections["initial"][0]
    if initial not in states:
        raise ValueError(f"State awal '{initial}' tidak ada di dalam #states.")

    accepting = set(sections["accepting"])
    for acc in accepting:
        if acc not in states:
            raise ValueError(f"State akhir '{acc}' tidak ada di dalam #states.")

    alphabet = set(sections["alphabet"])
    transitions = {s: {} for s in states}
    is_nfa = False

    for t_line in sections["transitions"]:
        match = re.match(r"^([^:]+):([^>]+)>(.+)$", t_line)
        if not match:
            raise ValueError(
                f"Format transisi salah pada '{t_line}'. "
                "Gunakan format: stateAsal:simbol>stateTujuan"
            )

        src = match.group(1).strip()
        symbol_in = match.group(2).strip()
        targets = [t.strip() for t in match.group(3).split(",") if t.strip()]

        if src not in states:
            raise ValueError(f"State asal '{src}' tidak terdaftar di #states.")
        if symbol_in != "$" and symbol_in not in alphabet:
            raise ValueError(f"Simbol '{symbol_in}' pada transisi tidak terdaftar di #alphabet.")
        if symbol_in == "$":
            is_nfa = True

        transitions[src].setdefault(symbol_in, set())
        for dst in targets:
            if dst not in states:
                raise ValueError(f"State tujuan '{dst}' tidak terdaftar di #states.")
            transitions[src][symbol_in].add(dst)

        if len(transitions[src][symbol_in]) > 1:
            is_nfa = True

    if not is_nfa:
        for state_item in states:
            for alpha_sym in alphabet:
                if len(transitions[state_item].get(alpha_sym, set())) != 1:
                    is_nfa = True
                    break

    return {
        "states": states,
        "initial": initial,
        "accepting": accepting,
        "alphabet": alphabet,
        "transitions": transitions,
        "is_nfa": is_nfa,
    }


def build_text_from_parts(
    states_str: str,
    initial_str: str,
    accepting_str: str,
    alphabet_str: str,
    trans_str: str,
) -> str:
    """Menggabungkan isian form terpandu menjadi format teks formal."""
    lines = ["#states"]
    lines.extend([s.strip() for s in states_str.split(",") if s.strip()])
    lines.append("#initial")
    if initial_str.strip():
        lines.append(initial_str.strip())
    lines.append("#accepting")
    lines.extend([s.strip() for s in accepting_str.split(",") if s.strip()])
    lines.append("#alphabet")
    lines.extend([s.strip() for s in alphabet_str.split(",") if s.strip()])
    lines.append("#transitions")
    for line in trans_str.splitlines():
        if line.strip():
            lines.append(line.strip())
    return "\n".join(lines)


def epsilon_closure(state_set: set, transitions: dict) -> set:
    """Menghitung himpunan state yang dapat dicapai melalui transisi epsilon ($)."""
    closure = set(state_set)
    stack = list(state_set)
    while stack:
        curr = stack.pop()
        for nxt in transitions.get(curr, {}).get("$", set()):
            if nxt not in closure:
                closure.add(nxt)
                stack.append(nxt)
    return closure


def step_states(current_set: set, symbol: str, transitions: dict) -> set:
    """Menghitung perpindahan state berikutnya berdasarkan satu simbol input."""
    next_set = set()
    for state_item in current_set:
        next_set.update(transitions.get(state_item, {}).get(symbol, set()))
    return epsilon_closure(next_set, transitions)


def find_multiple_samples(machine: dict, want_accepted: bool, limit: int = 3) -> list:
    """Mencari beberapa contoh string yang diterima atau ditolak oleh mesin aktif."""
    alphabet = sorted(list(machine["alphabet"]))
    if not alphabet:
        return []
    start_closure = frozenset(epsilon_closure({machine["initial"]}, machine["transitions"]))
    queue = [(start_closure, "")]
    visited = {(start_closure, 0)}
    found = []
    while queue and len(found) < limit:
        curr_states, path = queue.pop(0)
        is_acc = any(s in machine["accepting"] for s in curr_states)
        if len(path) >= 1 and is_acc == want_accepted:
            found.append(path)
        if len(path) >= 6:
            continue
        for alpha_sym in alphabet:
            nxt = frozenset(step_states(set(curr_states), alpha_sym, machine["transitions"]))
            if (nxt, len(path) + 1) not in visited:
                visited.add((nxt, len(path) + 1))
                queue.append((nxt, path + alpha_sym))
    return found


def generate_random_string(alphabet: set, length: int = 4) -> str:
    """Membuat string uji acak dari himpunan alfabet mesin."""
    if not alphabet:
        return ""
    alpha_list = sorted(list(alphabet))
    return "".join(random.choice(alpha_list) for _ in range(length))


def build_graphviz_dot(machine: dict, active_states: set, mode: str) -> str:
    """Menyusun kode DOT Graphviz untuk visualisasi diagram transisi."""
    lines = [
        "digraph FSM {",
        "  rankdir=LR;",
        '  bgcolor="#ffffff";',
        '  pad="0.2";',
        '  nodesep="0.5";',
        '  ranksep="0.75";',
        '  node [fontname="Arial", fontsize=14, style=filled, width=0.62, height=0.62];',
        '  edge [fontname="Arial", fontsize=13, color="#334155", penwidth=1.6];',
        '  __start [shape=point, width=0.18, color="#0f172a"];',
        f'  __start -> "{machine["initial"]}" [label=" start", fontsize=11, fontcolor="#475569"];',
    ]

    for state_item in machine["states"]:
        is_accepting = state_item in machine["accepting"]
        shape = "doublecircle" if is_accepting else "circle"

        if state_item in active_states:
            if mode == "accepted" and is_accepting:
                fillcolor = "#86efac"
                color = "#15803d"
                penwidth = "3.2"
            elif mode == "rejected":
                fillcolor = "#fca5a5"
                color = "#b91c1c"
                penwidth = "3.2"
            else:
                fillcolor = "#fde047"
                color = "#ca8a04"
                penwidth = "3.0"
        else:
            fillcolor = "#f8fafc"
            color = "#1e293b"
            penwidth = "1.8"

        lines.append(
            f'  "{state_item}" [shape={shape}, fillcolor="{fillcolor}", '
            f'color="{color}", penwidth={penwidth}];'
        )

    edge_labels = {}
    for src, trans_map in machine["transitions"].items():
        for alpha_sym, targets in trans_map.items():
            disp_sym = "ε" if alpha_sym == "$" else alpha_sym
            for dst in targets:
                edge_labels.setdefault((src, dst), []).append(disp_sym)

    for (src, dst), labels in edge_labels.items():
        label_str = ", ".join(labels)
        lines.append(f'  "{src}" -> "{dst}" [label="  {label_str}  "];')

    lines.append("}")
    return "\n".join(lines)


# Inisialisasi state sesi aplikasi
if "fsm_text" not in st.session_state:
    st.session_state.fsm_text = PRESET_DFA
if "preset_desc" not in st.session_state:
    st.session_state.preset_desc = (
        "Aturan DFA aktif: Menerima string biner (0 dan 1) yang mengandung substring <b>'01'</b>."
    )
if "test_str" not in st.session_state:
    st.session_state.test_str = "0101"
if "automaton" not in st.session_state:
    st.session_state.automaton = parse_fsm(PRESET_DFA)
if "history" not in st.session_state:
    st.session_state.history = [
        epsilon_closure(
            {st.session_state.automaton["initial"]},
            st.session_state.automaton["transitions"],
        )
    ]
if "step_idx" not in st.session_state:
    st.session_state.step_idx = 0


def reset_simulation(new_str: str | None = None) -> None:
    """Mengatur ulang simulasi ke posisi state awal."""
    if new_str is not None:
        st.session_state.test_str = new_str
    machine = st.session_state.automaton
    current_str = st.session_state.test_str
    for char_item in current_str:
        if char_item not in machine["alphabet"]:
            allowed = ", ".join(sorted(machine["alphabet"]))
            st.error(f"Simbol '{char_item}' pada string uji tidak ada di #alphabet ({allowed})!")
            return
    st.session_state.history = [epsilon_closure({machine["initial"]}, machine["transitions"])]
    st.session_state.step_idx = 0


def step_forward() -> None:
    """Memajukan simulasi satu simbol input ke depan."""
    machine = st.session_state.automaton
    current_str = st.session_state.test_str
    current_idx = st.session_state.step_idx
    if current_idx < len(current_str):
        curr_states = st.session_state.history[current_idx]
        nxt_states = step_states(curr_states, current_str[current_idx], machine["transitions"])
        current_idx += 1
        if current_idx < len(st.session_state.history):
            st.session_state.history[current_idx] = nxt_states
        else:
            st.session_state.history.append(nxt_states)
        st.session_state.step_idx = current_idx


# Header utama aplikasi
st.markdown(
    """
<div class="app-banner">
    <h1>FSM Simulator — Simulator Finite State Automata (DFA dan NFA)</h1>
    <p>Simulasi visual langkah demi langkah untuk menguji apakah sebuah string diterima atau ditolak</p>
</div>
""",
    unsafe_allow_html=True,
)

# Tata letak 3 kolom sejajar
col_mesin, col_uji, col_graf = st.columns([1.0, 1.05, 1.35], gap="medium")

# Kolom 1 (Kiri): Definisi mesin
with col_mesin:
    with st.container(border=True):
        st.markdown('##### <span class="step-badge">1</span> Definisi Mesin', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-desc">Pilih contoh preset atau isi definisi <b>5 tupel</b> '
            "mesin (state, awal, akhir, alfabet, dan transisi), lalu klik <b>Buat Automaton</b> "
            "untuk menggambar diagram.</div>",
            unsafe_allow_html=True,
        )

        c_ex1, c_ex2 = st.columns(2)
        if c_ex1.button("Preset DFA", use_container_width=True):
            st.session_state.fsm_text = PRESET_DFA
            st.session_state.preset_desc = (
                "Aturan DFA aktif: Menerima string biner (0 dan 1) "
                "yang mengandung substring <b>'01'</b>."
            )
            st.session_state.automaton = parse_fsm(PRESET_DFA)
            reset_simulation("0101")
            st.rerun()

        if c_ex2.button("Preset NFA", use_container_width=True):
            st.session_state.fsm_text = PRESET_NFA
            st.session_state.preset_desc = (
                "Aturan NFA aktif: Menerima string huruf (a dan b) "
                "yang <b>diakhiri dengan 'ab'</b>."
            )
            st.session_state.automaton = parse_fsm(PRESET_NFA)
            reset_simulation("aaab")
            st.rerun()

        tab_teks, tab_form = st.tabs(["Teks Formal", "Form Terpandu"])

        with tab_teks:
            raw_input = st.text_area(
                "Definisi Teks FSM",
                value=st.session_state.fsm_text,
                height=235,
                label_visibility="collapsed",
            )
            if st.button(
                "Buat Automaton",
                type="primary",
                use_container_width=True,
                key="btn_create_text",
            ):
                try:
                    st.session_state.fsm_text = raw_input
                    st.session_state.preset_desc = (
                        "Mesin kustom aktif. Gunakan tombol pengisi contoh otomatis "
                        "di kolom tengah untuk menguji."
                    )
                    st.session_state.automaton = parse_fsm(raw_input)
                    reset_simulation("")
                    st.success("Mesin diperbarui!")
                    st.rerun()
                except ValueError as err:
                    st.error(f"Error: {err}")

        with tab_form:
            auto_curr = st.session_state.automaton
            f_states = st.text_input(
                "Daftar State",
                value=", ".join(auto_curr["states"]),
                placeholder="Contoh: q0, q1, q2",
            )
            f_c1, f_c2 = st.columns(2)
            f_init = f_c1.text_input(
                "State Awal",
                value=auto_curr["initial"],
                placeholder="Contoh: q0",
            )
            f_acc = f_c2.text_input(
                "State Akhir",
                value=", ".join(sorted(auto_curr["accepting"])),
                placeholder="Contoh: q2",
            )
            f_alpha = st.text_input(
                "Alfabet",
                value=", ".join(sorted(auto_curr["alphabet"])),
                placeholder="Contoh: 0, 1",
            )

            trans_lines = []
            for s_from, t_map in auto_curr["transitions"].items():
                for sym_key, t_set in t_map.items():
                    if t_set:
                        trans_lines.append(f"{s_from}:{sym_key}>{','.join(sorted(t_set))}")
            f_trans = st.text_area(
                "Aturan Transisi",
                value="\n".join(trans_lines),
                height=82,
                placeholder="Contoh: q0:0>q1",
            )

            if st.button(
                "Buat Automaton",
                type="primary",
                use_container_width=True,
                key="btn_create_form",
            ):
                try:
                    combined_text = build_text_from_parts(
                        f_states, f_init, f_acc, f_alpha, f_trans
                    )
                    st.session_state.fsm_text = combined_text
                    st.session_state.preset_desc = (
                        "Mesin kustom aktif. Gunakan tombol pengisi contoh otomatis "
                        "di kolom tengah untuk menguji."
                    )
                    st.session_state.automaton = parse_fsm(combined_text)
                    reset_simulation("")
                    st.success("Mesin diperbarui!")
                    st.rerun()
                except ValueError as err:
                    st.error(f"Error: {err}")

# Kolom 2 (Tengah): Pengujian string dan kontrol simulasi
with col_uji:
    with st.container(border=True):
        st.markdown(
            '##### <span class="step-badge">2</span> Pengujian String dan Simulasi',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="section-desc">Ketik string uji atau klik tombol contoh otomatis. '
            "Gunakan <b>Step Forward</b> untuk maju 1 simbol, <b>Step Backward</b> untuk mundur, "
            "<b>Run All</b> untuk selesai, dan <b>Start / Reset</b> untuk mengulang.</div>",
            unsafe_allow_html=True,
        )

        auto = st.session_state.automaton
        st.markdown(
            f'<div class="rule-box">ℹ️ {st.session_state.preset_desc}</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="input-field-label">Masukkan String Uji:</div>',
            unsafe_allow_html=True,
        )
        in_col1, in_col2 = st.columns([2.6, 1.2])
        typed_str = in_col1.text_input(
            "Masukkan String Uji:",
            value=st.session_state.test_str,
            key="input_box_string",
            label_visibility="collapsed",
            placeholder="Ketik string uji di sini...",
        )
        if in_col2.button("Terapkan", use_container_width=True):
            reset_simulation(typed_str)
            st.rerun()

        if typed_str != st.session_state.test_str:
            reset_simulation(typed_str)
            st.rerun()

        acc_samples = find_multiple_samples(auto, True, limit=3)
        rej_samples = find_multiple_samples(auto, False, limit=3)

        st.markdown(
            '<div class="quick-btn-label">'
            "Klik tombol di bawah untuk isi contoh string otomatis:</div>",
            unsafe_allow_html=True,
        )
        btn_c1, btn_c2, btn_c3 = st.columns(3)
        if btn_c1.button(
            "✅ Diterima",
            use_container_width=True,
            help="Klik untuk mengisi otomatis contoh string yang diterima",
        ):
            chosen = random.choice(acc_samples) if acc_samples else ""
            reset_simulation(chosen)
            st.rerun()

        if btn_c2.button(
            "❌ Ditolak",
            use_container_width=True,
            help="Klik untuk mengisi otomatis contoh string yang ditolak",
        ):
            chosen = random.choice(rej_samples) if rej_samples else ""
            reset_simulation(chosen)
            st.rerun()

        if btn_c3.button(
            "🎲 Acak",
            use_container_width=True,
            help="Klik untuk mengisi otomatis string acak",
        ):
            chosen = generate_random_string(auto["alphabet"], 4)
            reset_simulation(chosen)
            st.rerun()

        if acc_samples or rej_samples:
            acc_txt = "`, `".join(acc_samples)
            rej_txt = "`, `".join(rej_samples)
            st.caption(f"Contoh diterima: `{acc_txt}` | Ditolak: `{rej_txt}`")

        idx = st.session_state.step_idx
        test_s = st.session_state.test_str

        st.markdown("**Pita Pembacaan String:**")
        if test_s:
            tape_html = "<div style='margin: 2px 0 8px 0;'>"
            for i, ch in enumerate(test_s):
                if i < idx:
                    bg, border = "#dbeafe", "#2563eb"
                elif i == idx:
                    bg, border = "#fde047", "#ca8a04"
                else:
                    bg, border = "#f1f5f9", "#cbd5e1"
                tape_html += (
                    f"<span style='display:inline-block;padding:4px 10px;margin:2px;"
                    f"border:2px solid {border};background:{bg};border-radius:5px;"
                    f"font-family:monospace;font-size:0.98rem;font-weight:bold;"
                    f"color:#0f172a;'>{ch}</span>"
                )
            tape_html += "</div>"
            st.markdown(tape_html, unsafe_allow_html=True)
        else:
            st.caption("String kosong (ε) sedang diuji.")

        k1, k2 = st.columns(2)
        if k1.button("Start / Reset", use_container_width=True):
            reset_simulation()
            st.rerun()

        if k2.button(
            "Run All (Selesai)",
            disabled=idx >= len(test_s),
            type="primary",
            use_container_width=True,
        ):
            while st.session_state.step_idx < len(test_s):
                step_forward()
            st.rerun()

        k3, k4 = st.columns(2)
        if k3.button("◀ Step Backward", disabled=idx <= 0, use_container_width=True):
            st.session_state.step_idx -= 1
            st.rerun()

        if k4.button("Step Forward ▶", disabled=idx >= len(test_s), use_container_width=True):
            step_forward()
            st.rerun()

# Kolom 3 (Kanan): Diagram transisi dan status akhir
with col_graf:
    with st.container(border=True):
        st.markdown(
            '##### <span class="step-badge">3</span> Diagram Transisi dan Status Akhir',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="section-desc">Diagram menampilkan perpindahan state secara visual. '
            "Warna lingkaran menunjukkan state yang sedang aktif dan hasil akhir pengujian string."
            "</div>",
            unsafe_allow_html=True,
        )

        active_now = st.session_state.history[st.session_state.step_idx]
        is_finished = st.session_state.step_idx == len(test_s)
        is_accepted = is_finished and any(s in auto["accepting"] for s in active_now)

        if not is_finished:
            status_mode = "running"
        elif is_accepted:
            status_mode = "accepted"
        else:
            status_mode = "rejected"

        m_type = "NFA (Nondeterministic)" if auto["is_nfa"] else "DFA (Deterministic)"
        active_label = f"{{ {', '.join(sorted(active_now))} }}" if active_now else "∅ (Kosong)"
        accept_label = f"{{ {', '.join(sorted(auto['accepting']))} }}"

        st.markdown(
            f"""
        <div class="info-grid">
            <div class="info-card">
                <div class="info-label">Tipe Mesin</div>
                <div class="info-val">{m_type}</div>
            </div>
            <div class="info-card">
                <div class="info-label">State Aktif</div>
                <div class="info-val">{active_label}</div>
            </div>
            <div class="info-card">
                <div class="info-label">State Akhir</div>
                <div class="info-val">{accept_label}</div>
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )

        if status_mode == "accepted":
            st.markdown(
                f'<div class="result-box res-accepted">'
                f"STATUS AKHIR: ACCEPTED (DITERIMA) — Berhenti di {active_label}</div>",
                unsafe_allow_html=True,
            )
        elif status_mode == "rejected":
            st.markdown(
                f'<div class="result-box res-rejected">'
                f"STATUS AKHIR: REJECTED (DITOLAK) — Berhenti di {active_label}</div>",
                unsafe_allow_html=True,
            )
        else:
            simbol_next = test_s[st.session_state.step_idx]
            st.markdown(
                f'<div class="result-box res-running">'
                f"Langkah {st.session_state.step_idx} dari {len(test_s)} — "
                f'Simbol berikutnya: <b>"{simbol_next}"</b></div>',
                unsafe_allow_html=True,
            )

        dot_graph = build_graphviz_dot(auto, active_now, status_mode)
        st.graphviz_chart(dot_graph, use_container_width=True)

        st.markdown(
            """
        <div class="legend-grid">
            <div class="legend-item"><span class="arrow-icon">→</span> <span><b>Panah start:</b> State Awal</span></div>
            <div class="legend-item">🟡 <span><b>Kuning:</b> Sedang berjalan</span></div>
            <div class="legend-item">⚪ <span><b>Lingkaran Tunggal:</b> State Biasa</span></div>
            <div class="legend-item">🟢 <span><b>Hijau:</b> Diterima (ACCEPTED)</span></div>
            <div class="legend-item">⭕ <span><b>Lingkaran Ganda:</b> State Akhir</span></div>
            <div class="legend-item">🔴 <span><b>Merah:</b> Ditolak (REJECTED)</span></div>
        </div>
        """,
            unsafe_allow_html=True,
        )