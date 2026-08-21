# 🌉 LabBridge
### HL7 v2 → FHIR Lab Result Converter

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://hl7-fhir-converter.streamlit.app/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FHIR R4](https://img.shields.io/badge/FHIR-R4-orange.svg)](https://hl7.org/fhir/R4/)
[![HL7 v2](https://img.shields.io/badge/HL7-v2.5-green.svg)](https://www.hl7.org/implement/standards/product_brief.cfm?product_id=185)

---

**LabBridge** is a free, open-source web application that instantly converts legacy **HL7 v2 laboratory messages** (ORU^R01) into **FHIR R4-compliant resources** — with built-in LOINC validation, FHIR conformance scoring, and bulk processing.

> Built for healthcare developers, lab informaticists, and health IT professionals who need a fast, reliable, no-setup tool for lab data interoperability.

---

## 🌐 Live Demo

👉 **[Try LabBridge Live](https://hl7-fhir-converter.streamlit.app/)**

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔄 **HL7 v2 → FHIR Conversion** | Converts ORU^R01 messages to FHIR R4 Bundle with DiagnosticReport & Observation resources |
| 🟢 **LOINC Validation** | Validates lab codes against 25+ common LOINC codes instantly |
| 📊 **FHIR Conformance Score** | Scores your output 0–100% across 8 FHIR conformance checks |
| 🔍 **Side-by-Side View** | Visual comparison of HL7 v2 input vs FHIR R4 output |
| 📁 **Bulk File Upload** | Convert multiple .hl7 files at once and download a combined FHIR Bundle |
| ⬇️ **JSON Export** | Download FHIR-compliant JSON for any converted result |
| 🔺 **Interpretation Flags** | Automatically flags High / Low / Abnormal lab values |
| 👤 **Patient Summary** | Extracts patient name, gender, DOB from PID segment |

---

## 📸 Screenshots

### Single Message Conversion
![Single Message](screenshots/single_message.png)

### FHIR Validation Score
![FHIR Score](screenshots/fhir_score.png)

### Side-by-Side View
![Side by Side](screenshots/side_by_side.png)

### Bulk Upload
![Bulk Upload](screenshots/bulk_upload.png)

---

## 🚀 Quick Start

### Run Locally

```bash
# 1. Clone the repository
git clone https://github.com/KiranBurlakunta9/labbridge.git
cd labbridge

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

Then open your browser at `http://localhost:8501`

---

## 📋 Sample HL7 v2 Input

```
MSH|^~\&|LAB|HOSPITAL|||20240815||ORU^R01|12345|P|2.5
PID|1||PAT001^^^HOSPITAL||DOE^JOHN||19800101|M
OBR|1|||2339-0^Glucose^LN
OBX|1|NM|2339-0^Glucose^LN||95|mg/dL|70-99|H|||F
```

## 📦 FHIR R4 Output

```json
{
  "resourceType": "Bundle",
  "type": "collection",
  "entry": [{
    "resource": {
      "resourceType": "Observation",
      "status": "final",
      "category": [{"coding": [{"code": "laboratory"}]}],
      "code": {
        "coding": [{
          "system": "http://loinc.org",
          "code": "2339-0",
          "display": "Glucose [Mass/volume] in Blood"
        }]
      },
      "subject": {"reference": "Patient/PAT001"},
      "valueQuantity": {"value": 95, "unit": "mg/dL"},
      "interpretation": [{"coding": [{"code": "H", "display": "High"}]}]
    }
  }]
}
```

---

## 🧪 Supported HL7 Segments

| Segment | Fields Extracted |
|---|---|
| **MSH** | Message datetime |
| **PID** | Patient ID, Name, DOB, Gender |
| **OBR** | Ordered test code |
| **OBX** | LOINC code, Value, Unit, Reference Range, Interpretation, Status |

---

## 🔬 Supported LOINC Codes

LabBridge includes built-in validation for 25+ common lab LOINC codes including:

- `2339-0` Glucose
- `718-7` Hemoglobin
- `2160-0` Creatinine
- `2823-3` Potassium
- `2951-2` Sodium
- `2093-3` Cholesterol
- `10839-9` Troponin I
- `1742-6` ALT
- `1920-8` AST
- And many more...

---

## 🏗️ Tech Stack

| Technology | Purpose |
|---|---|
| **Python 3.8+** | Core language |
| **Streamlit** | Web interface |
| **HL7 v2** | Input message format (ORU^R01) |
| **FHIR R4** | Output resource standard |
| **LOINC** | Lab code validation |
| **JSON** | FHIR output format |

---

## 🗺️ Roadmap

- [ ] PDF lab report export
- [ ] Lab trend charts (glucose over time)
- [ ] SNOMED CT code support
- [ ] REST API endpoint (FastAPI)
- [ ] FHIR validator API integration
- [ ] Support for ADT and ORM message types
- [ ] Epic / Cerner sandbox connection

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/add-pdf-export`)
3. Commit your changes (`git commit -m 'Add PDF export'`)
4. Push to the branch (`git push origin feature/add-pdf-export`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — free to use, modify, and distribute.

---

## 👨‍💻 Author

**Kiran Burlakunta**
- GitHub: [@KiranBurlakunta9](https://github.com/KiranBurlakunta9)
- App: [LabBridge on Streamlit](https://hl7-fhir-converter.streamlit.app/)

---

## 🌟 If LabBridge helped you, please give it a star! ⭐

> Built with ❤️ for the Healthcare Interoperability Community
