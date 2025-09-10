# app.py (v0.4-fixed)
# Streamlit UI with Plotly charts and clearer explanations

import math
import numpy as np
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

# ------------------ Page config ------------------
st.set_page_config(
    page_title="Semiconductor Modeling Lab",
    page_icon="🔬",
    layout="wide",
)

# ------------------ Global style ------------------
st.markdown(
    """
    <style>
    .app-subtle-card {background: var(--background-color); border: 1px solid rgb(230,232,235); border-radius: 14px; padding: 16px;}
    .metric-compact .stMetric {border: 1px solid rgba(0,0,0,0.06); border-radius: 12px; padding: 10px;}
    .kb-tip {border-left: 4px solid #4c7af2; padding-left: 10px;}
    .fine-print {opacity: 0.75; font-size: 0.9rem}
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------ Sidebar ------------------
with st.sidebar:
    st.header("Navigation")
    page = st.radio(
        "Go to",
        ["Home", "PN Junction", "MOS Capacitor", "MOSFET", "Etching Lab", "Glossary"],
        index=0,
    )
    st.divider()

    theme = st.selectbox(
        "Plot theme",
        ["plotly", "plotly_white", "plotly_dark", "ggplot2", "seaborn"],
        index=1,
    )
    accent = st.color_picker("Accent color", value="#4c7af2")

    beginner = st.toggle(
        "Beginner mode (simplified)",
        value=True,
        help="Hides advanced knobs and uses friendlier language.",
    )
    show_notes = st.toggle(
        "Show explanations",
        value=True,
        help="Displays plain-English explainers on each page.",
    )
    st.caption("Tip: Beginner mode keeps the math light; switch off to see more controls.")

def trace_color(_: int = 0):
    return accent

# ------------------ Constants ------------------
q = 1.602e-19        # C
eps0 = 8.854e-12     # F/m
eps_ox_rel = 3.9     # SiO2
eps_si_rel = 11.7    # Si
k_B = 1.380649e-23   # J/K

# ------------------ Header ------------------
st.title("Semiconductor Modeling Lab")
st.caption("v0.4 — cleaner UI, interactive Plotly graphs, and clearer explanations")

# ======================================================================
# HOME
# ======================================================================
if page == "Home":
    left, right = st.columns([1.2, 1])
    with left:
        st.markdown(
            """
            <div class='app-subtle-card'>
              <h3>Welcome 👋</h3>
              <p>This app helps you <b>see</b> how core semiconductor devices behave. Turn knobs, watch the plots update, and read short explainers.</p>
              <ul>
                <li><b>PN Junction</b>: what sets the built-in voltage and how doping shapes the profile.</li>
                <li><b>MOS Capacitor</b>: the classic C–V curve with clear regions: accumulation, depletion, inversion.</li>
                <li><b>MOSFET</b>: a simple long-channel model to build intuition for Id–Vg and Id–Vd.</li>
                <li><b>Etching Lab</b>: isotropic etch + ARDE; see how deep/narrow trenches slow down.</li>
              </ul>
              <p class='fine-print'>Switch plot themes in the sidebar and pick an accent color for traces.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            """
            <div class='app-subtle-card'>
              <h4>How to use</h4>
              <p class='kb-tip'>Keep <b>Beginner mode</b> on for friendlier inputs. Turn it off to reveal more parameters.</p>
              <p>Hover to see values. Zoom and pan are enabled.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ======================================================================
# PN JUNCTION
# ======================================================================
elif page == "PN Junction":
    st.subheader("PN Junction — built-in voltage and doping profile")

    c1, c2, c3 = st.columns(3)
    with c1:
        NA = st.number_input("P-side concentration NA (cm⁻³)", 1e14, 1e20, value=1e16, format="%.1e")
    with c2:
        ND = st.number_input("N-side concentration ND (cm⁻³)", 1e14, 1e20, value=1e16, format="%.1e")
    with c3:
        T = st.slider("Temperature (K)", 200, 400, 300)

    # Physics
    k_eV = 8.617e-5        # eV/K
    ni = 1.5e10 * (T/300.0)**1.5
    Vt = k_eV * T
    Vbi = Vt * np.log(NA * ND / (ni**2))

    m1, m2 = st.columns(2)
    m1.metric("Built-in potential Vbi", f"{Vbi:.2f} V")
    m2.metric("Thermal voltage kT/q", f"{Vt:.3f} V")

    # Plot (Plotly has no 'symlog'; use |doping| on log axis and annotate sides)
    x = np.linspace(-2.0, 2.0, 601)  # µm
    doping = np.where(x < 0, NA, ND)  # magnitudes for plot
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=x, y=doping, mode="lines",
            name="|Doping|",
            line=dict(color=trace_color(0), width=3),
            hovertemplate="x=%{x:.2f} µm<br>doping=%{y:.2e} cm⁻³<extra></extra>",
        )
    )
    fig.add_vline(x=0, line_width=1, line_dash="dash", line_color="gray")
    fig.add_annotation(x=-1.6, y=max(NA, ND)*1.05, text="P-side (acceptors −)", showarrow=False)
    fig.add_annotation(x=+1.6, y=max(NA, ND)*1.05, text="N-side (donors +)", showarrow=False)
    # log axis uses decades for 'range'
    fig.update_yaxes(type="log", range=[14, math.log10(max(NA, ND)*1.3)])
    fig.update_layout(
        template=theme,
        title="PN Junction Doping Profile (log magnitude)",
        xaxis_title="Position (µm)",
        yaxis_title="Doping concentration (cm⁻³)",
        height=380,
    )
    st.plotly_chart(fig, use_container_width=True)

    if show_notes:
        with st.expander("Explain it simply"):
            st.markdown(
                "- P-type has acceptors; N-type has donors.\n"
                "- When they touch, charges rearrange and create a tiny built-in battery (**Vbi**).\n"
                "- Heavier doping generally raises Vbi (within practical limits)."
            )

# ======================================================================
# MOS CAPACITOR — Ideal HF C–V (p-type substrate)
# ======================================================================
elif page == "MOS Capacitor":
    st.subheader("MOS Capacitor — C–V curve (ideal, high-frequency, p-type substrate)")

    c1, c2, c3 = st.columns(3)
    with c1:
        NA = st.number_input("Substrate doping NA (cm⁻³)", 1e14, 1e18,
                             value=(1e16 if beginner else 5e16), format="%.1e")
    with c2:
        tox_nm = st.number_input("Oxide thickness tox (nm)", 1.0, 100.0,
                                 value=(6.0 if beginner else 4.0), step=0.5)
    with c3:
        T = st.slider("Temperature (K)", 250, 400, 300)

    # Physics
    Vt_T = k_B*T/q
    ni = 1.5e10 * (T/300.0)**1.5
    tox_m = tox_nm * 1e-9
    Cox = eps0 * eps_ox_rel / tox_m          # F/m^2
    Cox_uF_cm2 = Cox * 1e6 / 1e4             # µF/cm^2
    eps_si = eps0 * eps_si_rel
    phiF = Vt_T * np.log(NA / ni)
    gamma = np.sqrt(2 * q * eps_si * NA * 1e6) / Cox  # V^0.5
    Vfb = 0.0
    Vt_ideal = Vfb + 2*phiF + gamma * np.sqrt(2*phiF)

    Vg = np.linspace(Vfb - 2.0, Vt_ideal + 2.0, 450)
    C_per_area = np.zeros_like(Vg)

    def Cdep_from_psis(psi_s):
        NA_m3 = NA * 1e6
        Wd = np.sqrt(2 * eps_si * np.maximum(psi_s, 1e-12) / (q * NA_m3))
        return eps_si / Wd

    # 1) Accumulation
    acc_mask = Vg <= Vfb
    C_per_area[acc_mask] = Cox

    # 2) Depletion (solve psi_s from Vg)
    def solve_psis(Vg_val):
        A = np.sqrt(2*q*eps_si*NA*1e6) / Cox
        y = 0.1
        for _ in range(50):
            f = y - A*np.sqrt(max(y, 0.0)) - (Vg_val - Vfb)
            if y <= 1e-12:
                y = 1e-6
            df = 1.0 - A/(2.0*np.sqrt(y))
            y_new = y - f/df
            if y_new < 0:
                y_new = y/2
            if abs(y_new - y) < 1e-7:
                y = y_new
                break
            y = y_new
        return max(min(y, 2*phiF), 0.0)

    dep_mask = (Vg > Vfb) & (Vg <= Vt_ideal)
    psi_s_vals = np.array([solve_psis(v) for v in Vg[dep_mask]])
    Cdep_vals = Cdep_from_psis(psi_s_vals)
    C_per_area[dep_mask] = (Cox * Cdep_vals) / (Cox + Cdep_vals)

    # 3) Inversion (HF clamp)
    inv_mask = Vg > Vt_ideal
    Cdep_max = Cdep_from_psis(2*phiF)
    C_per_area[inv_mask] = (Cox * Cdep_max) / (Cox + Cdep_max)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=Vg, y=C_per_area * 1e6 / 1e4, mode="lines",
                             name="C/area", line=dict(color=trace_color(0), width=3)))
    fig.add_vline(x=Vfb, line_width=1, line_dash="dash", line_color="gray")
    fig.add_vline(x=Vt_ideal, line_width=1, line_dash="dash", line_color="gray")
    fig.add_annotation(x=Vfb, y=max(C_per_area*1e6/1e4)*0.95, text="Vfb", showarrow=False, yanchor="top")
    fig.add_annotation(x=Vt_ideal, y=max(C_per_area*1e6/1e4)*0.95, text="Vt", showarrow=False, yanchor="top")
    fig.update_layout(
        template=theme,
        title="MOS Capacitor — Ideal HF C–V",
        xaxis_title="Gate Voltage Vg (V)",
        yaxis_title="Capacitance per area (µF/cm²)",
        height=420,
    )
    st.plotly_chart(fig, use_container_width=True)

    m1, m2, m3 = st.columns(3)
    m1.metric("Cox", f"{Cox_uF_cm2:.3f} µF/cm²")
    m2.metric("φF", f"{phiF:.3f} V")
    m3.metric("Vt (ideal HF)", f"{Vt_ideal:.2f} V")

    if show_notes:
        with st.expander("What am I looking at?"):
            st.markdown(
                "- The curve shows how capacitance changes as you sweep the gate.\n"
                "- Left: accumulation → capacitance high (≈ Cox).\n"
                "- Middle: depletion → capacitance drops.\n"
                "- Right: inversion (high-frequency) → capacitance stays low."
            )

# ======================================================================
# MOSFET — long-channel nMOS (classic model)
# ======================================================================
elif page == "MOSFET":
    st.subheader("MOSFET — long-channel nMOS (classic model)")

    c1, c2, c3 = st.columns(3)
    with c1:
        tox_nm = st.number_input("Oxide thickness tox (nm)", 1.0, 100.0,
                                 value=(6.0 if beginner else 5.0), step=0.5)
        W_um = st.number_input("Width W (µm)", 0.1, 1000.0,
                               value=(10.0 if beginner else 20.0), step=0.1)
        L_um = st.number_input("Length L (µm)", 0.05, 1000.0,
                               value=(1.0 if beginner else 0.8), step=0.05)
    with c2:
        mu_n_cms = st.number_input("Mobility μn (cm²/V·s)", 50.0, 1000.0,
                                   value=(300.0 if beginner else 250.0), step=10.0)
        NA = st.number_input("Substrate doping NA (cm⁻³)", 1e14, 1e18, value=1e16, format="%.1e")
        T = st.slider("Temperature (K)", 250, 400, 300)
    with c3:
        Vfb = st.number_input("Flat-band Vfb (V)", -1.0, 1.0, value=0.0, step=0.05)
        VSB = st.number_input("Body bias VSB (V)", 0.0, 2.0, value=(0.0 if beginner else 0.2), step=0.05)
        lam = st.number_input("λ (channel-length modulation, 1/V)", 0.0, 0.2,
                              value=(0.02 if beginner else 0.04), step=0.005)

    log_scale = st.checkbox("Log scale for ID", value=False)

    # Derived params
    Vt_T = k_B*T/q
    ni = 1.5e10 * (T/300.0)**1.5
    tox_m = tox_nm * 1e-9
    Cox = eps0*eps_ox_rel/tox_m
    eps_si = eps0*eps_si_rel
    phiF = Vt_T*np.log(NA/ni)
    gamma = np.sqrt(2*q*eps_si*NA*1e6)/Cox
    Vth = Vfb + 2*phiF + gamma*(np.sqrt(max(2*phiF+VSB, 1e-12)) - np.sqrt(2*phiF))

    mu_n = mu_n_cms * 1e-4  # cm²→m²
    W = W_um * 1e-6
    L = L_um * 1e-6
    beta = mu_n * Cox * (W / L)  # A/V²

    def ids_model(Vgs, Vds):
        Vov = Vgs - Vth
        if Vov <= 0:
            return 1e-12 * np.exp(Vov/0.08)  # soft subthreshold tail for plotting
        Vdsat = Vov
        if Vds < Vdsat:
            return beta * (Vov*Vds - 0.5*Vds**2)
        else:
            return 0.5 * beta * Vov**2 * (1 + lam * max(Vds, 0.0))

    tab1, tab2 = st.tabs(["Id–Vg (VDS fixed)", "Id–Vd (VGS sweep)"])

    with tab1:
        Vds_fixed = st.slider("Choose VDS (for Id–Vg) (V)", 0.05, 2.0, 1.0, 0.05)
        Vgs_arr = np.linspace(0, max(1.5, Vth+1.0), 320)
        Id_vg = np.array([ids_model(vg, Vds_fixed) for vg in Vgs_arr])
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=Vgs_arr, y=Id_vg*1e3, mode="lines",
                                 name=f"VDS={Vds_fixed:.2f} V",
                                 line=dict(color=trace_color(0), width=3)))
        fig.add_vline(x=Vth, line_width=1, line_dash="dash", line_color="gray")
        y_annot = (np.max(Id_vg*1e3) if not log_scale else max(1e-6, np.max(Id_vg*1e3)*0.6))
        fig.add_annotation(x=Vth, y=y_annot, text="Vth", showarrow=False, yanchor="bottom")
        fig.update_layout(template=theme, title="Id–Vg (long-channel)",
                          xaxis_title="VGS (V)", yaxis_title="ID (mA)", height=420)
        if log_scale:
            ymax = max(np.max(Id_vg*1e3), 1e-6)
            fig.update_yaxes(type="log", range=[-6, math.log10(ymax)])
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        Vgs_max = st.slider("Max VGS (for sweep) (V)", max(0.6, Vth+0.2), 3.0, max(1.8, Vth+0.6), 0.1)
        n_curves = st.slider("Number of curves", 2, 6, 4)
        Vds_arr = np.linspace(0, 2.0, 250)
        Vgs_list = np.linspace(max(0.0, Vth-0.2), Vgs_max, n_curves)
        fig2 = go.Figure()
        for vg in Vgs_list:
            Id_vd = np.array([ids_model(vg, vd) for vd in Vds_arr])
            fig2.add_trace(go.Scatter(x=Vds_arr, y=Id_vd*1e3, mode="lines",
                                      name=f"VGS={vg:.2f} V", line=dict(width=3)))
            Vov = max(0.0, vg - Vth)
            if Vov > 0:
                fig2.add_vline(x=Vov, line_width=1, line_dash="dot", line_color="gray")
        fig2.update_layout(template=theme, title="Id–Vd (family of curves)",
                           xaxis_title="VDS (V)", yaxis_title="ID (mA)", height=420)
        if log_scale:
            fig2.update_yaxes(type="log", range=[-6, 2])
        st.plotly_chart(fig2, use_container_width=True)

    m1, m2, m3 = st.columns(3)
    m1.metric("Threshold Vth", f"{Vth:.3f} V")
    m2.metric("β = μCox·W/L", f"{beta:.3e} A/V²")
    m3.metric("Body factor γ", f"{gamma:.3f} √V")

    if show_notes:
        with st.expander("Quick intuition"):
            st.markdown(
                "- Gate voltage creates a channel: below Vth it’s off; above Vth current rises.\n"
                "- Shorter L or wider W raises current (β grows).\n"
                "- Positive body bias VSB raises Vth, so it turns on later."
            )

# ======================================================================
# ETCHING LAB — isotropic + ARDE
# ======================================================================
elif page == "Etching Lab":
    st.subheader("Etching Lab — isotropic wet etch with ARDE (depth slow-down)")

    c1, c2 = st.columns(2)
    with c1:
        mask_open = st.number_input("Mask opening (µm)", 0.1, 200.0,
                                    value=(10.0 if beginner else 6.0), step=0.1)
        rate_base = st.number_input("Base etch rate (µm/min)", 0.01, 10.0,
                                    value=(1.2 if beginner else 1.5), step=0.01)
        alpha_arde = st.slider("ARDE strength α", 0.0, 2.0, (0.6 if beginner else 0.8), 0.05)
    with c2:
        t_total = st.number_input("Time (min)", 0.0, 300.0, value=(8.0 if beginner else 12.0), step=0.5)
        film_thickness = st.number_input("Film thickness (µm)", 0.1, 200.0,
                                         value=(8.0 if beginner else 10.0), step=0.1)
        invert_depth_axis = st.checkbox("Depth axis downward", value=True)

    # Time stepping
    if t_total == 0:
        depth = 0.0
        t_arr = np.array([0.0])
        d_arr = np.array([0.0])
    else:
        dt = max(t_total / 500, 0.01)
        steps = int(np.ceil(t_total / dt))
        depth = 0.0
        t_arr = np.zeros(steps + 1)
        d_arr = np.zeros(steps + 1)

        for i in range(1, steps + 1):
            width_now = max(0.0, mask_open - 2.0 * depth)  # isotropic: lateral = vertical
            eps = 1e-6
            ar = depth / max(width_now, eps)
            rate_eff = rate_base / (1.0 + alpha_arde * ar)
            d_next = depth + rate_eff * dt

            if d_next >= film_thickness:
                depth = film_thickness
                t_arr[i] = min(i*dt, t_total)
                d_arr[i] = depth
                t_arr = t_arr[:i+1]
                d_arr = d_arr[:i+1]
                break
            if width_now <= 0.0:
                t_arr[i] = min(i*dt, t_total)
                d_arr[i] = depth
                t_arr = t_arr[:i+1]
                d_arr = d_arr[:i+1]
                break

            depth = d_next
            t_arr[i] = min(i*dt, t_total)
            d_arr[i] = depth

    undercut = depth
    final_line = max(0.0, mask_open - 2.0 * undercut)

    m1, m2, m3 = st.columns(3)
    m1.metric("Etch depth", f"{depth:.2f} µm")
    m2.metric("Undercut (each side)", f"{undercut:.2f} µm")
    m3.metric("Final linewidth", f"{final_line:.2f} µm")

    # Visuals
    left, right = st.columns([1.4, 1.0])

    with left:
        z = np.linspace(0, max(depth, 1e-9), 350)
        width_vs_z = np.maximum(0.0, mask_open - 2 * z)
        fig1 = go.Figure()
        fig1.add_trace(
            go.Scatter(
                x=np.r_[0, width_vs_z, 0],
                y=np.r_[z[0], z, z[-1]],
                fill="toself",
                name="Etched cavity",
                mode="lines",
                line=dict(color=trace_color(0)),
                fillcolor=px.colors.sample_colorscale("Blues", [0.4])[0],
            )
        )
        fig1.add_vline(x=mask_open, line_width=1, line_dash="dash", line_color="gray")
        fig1.add_hline(y=film_thickness, line_width=1, line_dash="dot", line_color="gray")
        fig1.update_layout(
            template=theme,
            title="Opening Width vs Depth (Isotropic + ARDE)",
            xaxis_title="Opening width (µm)",
            yaxis_title="Depth (µm)",
            height=420,
        )
        if invert_depth_axis:
            fig1.update_yaxes(autorange="reversed")
        st.plotly_chart(fig1, use_container_width=True)

    with right:
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=t_arr, y=d_arr, mode="lines",
                                  name="Depth(t)", line=dict(color=trace_color(0), width=3)))
        fig2.update_layout(
            template=theme,
            title="Etch Depth vs Time (ARDE)",
            xaxis_title="Time (min)",
            yaxis_title="Depth (µm)",
            height=420,
        )
        st.plotly_chart(fig2, use_container_width=True)

    if show_notes:
        with st.expander("Plain-English explanation"):
            st.markdown(
                "- Isotropic etch removes material downward and sideways at similar rates, so the opening narrows as it goes deeper.\n"
                "- ARDE (aspect-ratio dependent etching) slows the rate in deep, narrow features because chemistry and by-products move less freely."
            )

# ======================================================================
# GLOSSARY
# ======================================================================
elif page == "Glossary":
    st.subheader("Glossary — quick definitions")
    st.markdown(
        """
        - Doping — adding special atoms to silicon to change carrier concentration.
        - P-type / N-type — P has holes (missing electrons); N has extra electrons.
        - PN Junction — boundary between P and N that creates a built-in voltage.
        - MOS — metal–oxide–semiconductor stack (gate, oxide, silicon).
        - Capacitance (C) — how much charge per volt a device can store.
        - C–V curve — capacitance vs gate voltage; reveals surface behavior.
        - MOSFET — a transistor; gate voltage controls source–drain current.
        - Threshold voltage (Vth) — gate voltage where a conducting channel forms.
        - ARDE — aspect-ratio dependent etching: deep, narrow holes etch more slowly.
        """
    )
    st.info("Keep Beginner mode on to see simpler controls and tooltips across the app.")
