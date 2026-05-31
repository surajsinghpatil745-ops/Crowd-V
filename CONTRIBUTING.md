# Contributing to Crowd V

Thank you for your interest in contributing to Crowd V! This project is designed to help secure environments with AI-enabled camera monitoring and analytics.

## How to Contribute

1. Fork the repository.
2. Create a feature branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. Make your changes.
4. Run tests and verify the project still works.
5. Submit a pull request describing your changes.

## Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/<your-org>/Crowd-V.git
   cd "Crowd V"
   ```
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Project

- Main GUI: `python crowd_intel/main_gui_fixed.py`
- Streamlit dashboard: `streamlit run crowd_intel/dashboard_app.py`
- Tkinter UI: `python app.py`
- DearPyGUI UI: `python app_dpg.py`

## Reporting Issues

Please use the issue templates when filing bugs or requesting features.

## Pull Request Checklist

- [ ] Code is well-formatted and readable
- [ ] All new features have appropriate documentation
- [ ] Existing tests still pass
- [ ] Added or updated tests for new behavior
- [ ] No sensitive secrets or credentials are included
