import streamlit as st
import json
import uuid
from datetime import datetime

st.set_page_config(page_title="HL7 v2 → FHIR Converter", layout="wide")

st.title("🏥 HL7 v2 → FHIR Converter")
st.write("Hospital Lab Result Converter Tool — with LOINC Validation & FHIR Scoring")

# ─────────────────────────────────────────────
# LOINC CODE DICTIONARY (common lab tests)
# ─────────────────────────────────────────────
LOINC_CODES = {
    "2339-0":  {"display": "Glucose [Mass/volume] in Blood",           "unit": "mg/dL"},
    "2160-0":  {"display": "Creatinine [Mass/volume] in Serum",        "unit": "mg/dL"},
    "2345-7":  {"display": "Glucose [Mass/volume] in Serum or Plasma", "unit": "mg/dL"},
    "718-7":   {"display": "Hemoglobin [Mass/volume] in Blood",        "unit": "g/dL"},
    "4544-3":  {"display": "Hematocrit [Volume Fraction] of Blood",    "unit": "%"},
    "2823-3":  {"display": "Potassium [Moles/volume] in Serum",        "unit": "mEq/L"},
    "2951-2":  {"display": "Sodium [Moles/volume] in Serum",           "unit": "mEq/L"},
    "2075-0":  {"display": "Chloride [Moles/volume] in Serum",         "unit": "mEq/L"},
    "2028-9":  {"display": "Carbon dioxide [Moles/volume] in Serum",   "unit": "mEq/L"},
    "3094-0":  {"display": "Urea nitrogen [Mass/volume] in Serum",     "unit": "mg/dL"},
    "1742-6":  {"display": "Alanine aminotransferase in Serum",        "unit": "U/L"},
    "1920-8":  {"display": "Aspartate aminotransferase in Serum",      "unit": "U/L"},
    "6768-6":  {"display": "Alkaline phosphatase in Serum",            "unit": "U/L"},
    "1975-2":  {"display": "Bilirubin total in Serum",                 "unit": "mg/dL"},
    "2085-9":  {"display": "HDL Cholesterol",                          "unit": "mg/dL"},
    "2089-1":  {"display": "LDL Cholesterol",                          "unit": "mg/dL"},
    "2093-3":  {"display": "Cholesterol total in Serum",               "unit": "mg/dL"},
    "2571-8":  {"display": "Triglycerides in Serum",                   "unit": "mg/dL"},
    "6301-6":  {"display": "INR in Platelet poor plasma",              "unit": ""},
    "5902-2":  {"display": "Prothrombin time (PT)",                    "unit": "s"},
    "33914-3": {"display": "eGFR (CKD-EPI)",                           "unit": "mL/min/1.73m2"},
    "17861-6": {"display": "Calcium in Serum",                         "unit": "mg/dL"},
    "2777-1":  {"display": "Phosphate in Serum",                       "unit": "mg/dL"},
    "10839-9": {"display": "Troponin I cardiac",                       "unit": "ng/mL"},
    "33762-6": {"display": "NT-proBNP in Serum",                       "unit": "pg/mL"},
}

# ─────────────────────────────────────────────
# CONVERSION FUNCTION
# ─────────────────────────────────────────────
def convert_hl7_to_fhir(hl7_text):
    lines = hl7_text.strip().split("\n")
    observations = []
    patient_id = "unknown"
    patient_name = ""
    dob = ""
    gender = ""
    ordered_test = ""
    message_dt = ""

    for line in lines:
        line = line.strip()
        parts = line.split("|")

        if line.startswith("MSH") and len(parts) > 6:
            message_dt = parts[6]

        if line.startswith("PID") and len(parts) > 5:
            patient_id = parts[3].split("^")[0] if len(parts) > 3 else "unknown"
            name_parts = parts[5].split("^") if len(parts) > 5 else []
            patient_name = f"{name_parts[1]} {name_parts[0]}" if len(name_parts) >= 2 else parts[5]
            dob = parts[7] if len(parts) > 7 else ""
            gender = "male" if (len(parts) > 8 and parts[8].upper() == "M") else \
                     "female" if (len(parts) > 8 and parts[8].upper() == "F") else "unknown"

        if line.startswith("OBR") and len(parts) > 4:
            obr_code = parts[4].split("^") if len(parts) > 4 else []
            ordered_test = obr_code[1] if len(obr_code) > 1 else ""

        if line.startswith("OBX") and len(parts) > 5:
            code_parts = parts[3].split("^") if len(parts) > 3 else []
            loinc_code = code_parts[0] if code_parts else ""
            loinc_info = LOINC_CODES.get(loinc_code, {})
            display = loinc_info.get("display", code_parts[1] if len(code_parts) > 1 else "Unknown")
            loinc_valid = loinc_code in LOINC_CODES

            value_str = parts[5] if len(parts) > 5 else ""
            unit = parts[6] if len(parts) > 6 else ""
            ref_range = parts[7] if len(parts) > 7 else ""
            interp = parts[8] if len(parts) > 8 else ""
            status_map = {"F": "final", "P": "preliminary", "C": "corrected", "X": "cancelled"}
            obs_status = status_map.get(parts[11] if len(parts) > 11 else "F", "final")

            try:
                value_num = float(value_str)
                value_quantity = {"value": value_num, "unit": unit, "system": "http://unitsofmeasure.org"}
            except ValueError:
                value_quantity = None

            obs = {
                "resourceType": "Observation",
                "id": str(uuid.uuid4()),
                "status": obs_status,
                "category": [{
                    "coding": [{
                        "system": "http://terminology.hl7.org/CodeSystem/observation-category",
                        "code": "laboratory",
                        "display": "Laboratory"
                    }]
                }],
                "code": {
                    "coding": [{
                        "system": "http://loinc.org",
                        "code": loinc_code,
                        "display": display
                    }]
                },
                "subject": {"reference": f"Patient/{patient_id}"},
                "effectiveDateTime": message_dt,
                "_loinc_valid": loinc_valid,
                "_loinc_code": loinc_code,
                "_raw_value": value_str,
                "_interp": interp,
            }

            if value_quantity:
                obs["valueQuantity"] = value_quantity

            if ref_range and "-" in ref_range:
                ranges = ref_range.split("-")
                try:
                    obs["referenceRange"] = [{
                        "low":  {"value": float(ranges[0])},
                        "high": {"value": float(ranges[1])}
                    }]
                except ValueError:
                    pass

            if interp:
                interp_map = {"H": "High", "L": "Low", "N": "Normal", "A": "Abnormal"}
                obs["interpretation"] = [{
                    "coding": [{
                        "system": "http://terminology.hl7.org/CodeSystem/v3-ObservationInterpretation",
                        "code": interp,
                        "display": interp_map.get(interp, interp)
                    }]
                }]

            observations.append(obs)

    bundle = {
        "resourceType": "Bundle",
        "id": str(uuid.uuid4()),
        "type": "collection",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "entry": [{"resource": obs} for obs in observations]
    }

    meta = {
        "patient_id": patient_id,
        "patient_name": patient_name,
        "dob": dob,
        "gender": gender,
        "ordered_test": ordered_test,
        "observations": observations
    }

    return bundle, meta

# ─────────────────────────────────────────────
# FHIR VALIDATION SCORE
# ─────────────────────────────────────────────
def validate_fhir(bundle, observations):
    checks = []
    score = 0
    total = 0

    def check(label, passed, tip=""):
        nonlocal score, total
        total += 1
        if passed:
            score += 1
        checks.append({"label": label, "passed": passed, "tip": tip})

    check("Bundle resourceType present",   bundle.get("resourceType") == "Bundle")
    check("Bundle has entries",            len(bundle.get("entry", [])) > 0,
          "No OBX segments found in message")
    check("Bundle has timestamp",          bool(bundle.get("timestamp")))

    for obs in observations:
        code = obs.get("code", {}).get("coding", [{}])[0].get("code", "")
        check(f"LOINC code '{code}' is valid",  obs.get("_loinc_valid", False),
              f"Code {code} not found in LOINC dictionary")
        check(f"Observation '{code}' has value", "valueQuantity" in obs or obs.get("_raw_value"),
              "OBX-5 value is missing")
        check(f"Observation '{code}' has status", bool(obs.get("status")))
        check(f"Observation '{code}' has subject", bool(obs.get("subject", {}).get("reference")))
        check(f"Observation '{code}' has category", bool(obs.get("category")))

    pct = int((score / total) * 100) if total > 0 else 0
    return checks, pct

# ─────────────────────────────────────────────
# UI TABS
# ─────────────────────────────────────────────
tab1, tab2 = st.tabs(["📋 Single Message", "📁 Bulk Upload"])

# ══════════════════════════════════════════════
# TAB 1 — SINGLE MESSAGE
# ══════════════════════════════════════════════
with tab1:
    sample = """MSH|^~\\&|LAB|HOSPITAL|||20240815||ORU^R01|12345|P|2.5
PID|1||PAT001^^^HOSPITAL||DOE^JOHN||19800101|M
OBR|1|||2339-0^Glucose^LN
OBX|1|NM|2339-0^Glucose^LN||95|mg/dL|70-99|H|||F"""

    hl7_input = st.text_area("Paste HL7 v2 Message:", value=sample, height=200)

    if st.button("🔄 Convert to FHIR", key="single"):
        try:
            bundle, meta = convert_hl7_to_fhir(hl7_input)
            observations = meta["observations"]

            # ── Patient Summary Card ──
            st.markdown("---")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("👤 Patient",  meta["patient_name"] or meta["patient_id"])
            c2.metric("⚥ Gender",   meta["gender"].capitalize())
            c3.metric("🎂 DOB",      meta["dob"] or "N/A")
            c4.metric("🧪 Tests",    len(observations))

            # ── FHIR Validation Score ──
            st.markdown("---")
            checks, pct = validate_fhir(bundle, observations)
            col_score, col_bar = st.columns([1, 3])
            with col_score:
                color = "🟢" if pct >= 80 else "🟡" if pct >= 50 else "🔴"
                st.markdown(f"### {color} FHIR Score")
                st.markdown(f"## {pct}%")
            with col_bar:
                st.progress(pct / 100)
                passed = sum(1 for c in checks if c["passed"])
                st.caption(f"{passed} of {len(checks)} checks passed")
                with st.expander("📋 View validation details"):
                    for c in checks:
                        icon = "✅" if c["passed"] else "❌"
                        tip = f" — *{c['tip']}*" if not c["passed"] and c["tip"] else ""
                        st.markdown(f"{icon} {c['label']}{tip}")

            # ── Side-by-Side View ──
            st.markdown("---")
            st.subheader("🔍 Side-by-Side: HL7 v2  →  FHIR R4")
            left, right = st.columns(2)

            with left:
                st.markdown("**📨 HL7 v2 Input**")
                for line in hl7_input.strip().split("\n"):
                    seg = line[:3]
                    color_map = {"MSH": "#1a1a2e", "PID": "#16213e", "OBR": "#0f3460", "OBX": "#533483"}
                    bg = color_map.get(seg, "#2d2d2d")
                    st.markdown(
                        f'<div style="background:{bg};color:#eee;padding:6px 10px;'
                        f'border-radius:4px;margin:3px 0;font-family:monospace;font-size:12px">'
                        f'<b style="color:#f9ca24">{seg}</b> {line[3:]}</div>',
                        unsafe_allow_html=True
                    )

            with right:
                st.markdown("**📦 FHIR R4 Output**")
                for obs in observations:
                    code = obs.get("code", {}).get("coding", [{}])[0]
                    loinc = code.get("code", "")
                    display = code.get("display", "")
                    val = obs.get("valueQuantity", {})
                    valid = obs.get("_loinc_valid", False)
                    interp = obs.get("_interp", "")

                    badge = "🟢 Valid LOINC" if valid else "🔴 Unknown LOINC"
                    interp_label = {"H": "🔺 High", "L": "🔻 Low", "N": "✅ Normal", "A": "⚠️ Abnormal"}.get(interp, "")

                    st.markdown(
                        f'<div style="background:#1e3a2f;border-left:4px solid #2ecc71;'
                        f'padding:10px;border-radius:4px;margin:6px 0">'
                        f'<b style="color:#2ecc71">{display}</b><br>'
                        f'<span style="color:#aaa;font-size:12px">LOINC: {loinc} &nbsp; {badge}</span><br>'
                        f'<span style="color:#fff;font-size:18px"><b>{val.get("value","")} {val.get("unit","")}</b></span>'
                        f'{" &nbsp; " + interp_label if interp_label else ""}'
                        f'</div>',
                        unsafe_allow_html=True
                    )

            # ── Full FHIR JSON ──
            st.markdown("---")
            st.subheader("📄 Full FHIR Bundle (JSON)")

            # Strip internal helper keys before display
            clean_bundle = json.loads(json.dumps(bundle))
            for entry in clean_bundle.get("entry", []):
                for k in ["_loinc_valid", "_loinc_code", "_raw_value", "_interp"]:
                    entry.get("resource", {}).pop(k, None)

            st.json(clean_bundle)

            col_dl1, col_dl2 = st.columns(2)
            with col_dl1:
                st.download_button(
                    "⬇️ Download FHIR JSON",
                    data=json.dumps(clean_bundle, indent=2),
                    file_name=f"fhir_output_{meta['patient_id']}.json",
                    mime="application/json"
                )

        except Exception as e:
            st.error(f"❌ Conversion Error: {str(e)}")

# ══════════════════════════════════════════════
# TAB 2 — BULK UPLOAD
# ══════════════════════════════════════════════
with tab2:
    st.subheader("📁 Upload Multiple HL7 Files")
    st.info("Upload one or more `.hl7` or `.txt` files containing HL7 v2 ORU^R01 messages.")

    uploaded_files = st.file_uploader(
        "Choose HL7 files",
        type=["hl7", "txt"],
        accept_multiple_files=True
    )

    if uploaded_files:
        if st.button("🔄 Convert All Files", key="bulk"):
            all_entries = []
            results_summary = []

            for f in uploaded_files:
                try:
                    content = f.read().decode("utf-8")
                    bundle, meta = convert_hl7_to_fhir(content)
                    checks, pct = validate_fhir(bundle, meta["observations"])

                    all_entries.extend(bundle.get("entry", []))

                    results_summary.append({
                        "file": f.name,
                        "patient": meta["patient_name"] or meta["patient_id"],
                        "tests": len(meta["observations"]),
                        "score": pct,
                        "status": "✅ Success"
                    })
                except Exception as e:
                    results_summary.append({
                        "file": f.name,
                        "patient": "—",
                        "tests": 0,
                        "score": 0,
                        "status": f"❌ {str(e)}"
                    })

            # Summary table
            st.markdown("### 📊 Conversion Summary")
            st.markdown(
                "| File | Patient | Tests | FHIR Score | Status |\n"
                "|------|---------|-------|------------|--------|"
            )
            for r in results_summary:
                color = "🟢" if r["score"] >= 80 else "🟡" if r["score"] >= 50 else "🔴"
                st.markdown(
                    f"| {r['file']} | {r['patient']} | {r['tests']} "
                    f"| {color} {r['score']}% | {r['status']} |"
                )

            # Combined bundle download
            if all_entries:
                combined = {
                    "resourceType": "Bundle",
                    "id": str(uuid.uuid4()),
                    "type": "collection",
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "entry": all_entries
                }
                # Clean internal keys
                for entry in combined["entry"]:
                    for k in ["_loinc_valid", "_loinc_code", "_raw_value", "_interp"]:
                        entry.get("resource", {}).pop(k, None)

                st.markdown("---")
                st.download_button(
                    "⬇️ Download Combined FHIR Bundle",
                    data=json.dumps(combined, indent=2),
                    file_name="fhir_bulk_output.json",
                    mime="application/json"
                )
                st.success(f"✅ {len(all_entries)} observations converted across {len(uploaded_files)} files.")
