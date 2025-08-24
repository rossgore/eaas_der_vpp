git clone https://github.com/yourusername/epics-der-vpp-simulation.git
cd epics-der-vpp-simulation
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python examples/yorktown_24h.py
