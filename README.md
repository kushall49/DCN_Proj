# Transport Layer Protocol Simulator

An interactive Streamlit-based simulation app that demonstrates three transport layer flow control protocols:
- Stop-and-Wait
- Go-Back-N
- Selective Repeat

## Features

- Visual representation of packet transmission
- Interactive protocol selection
- Adjustable simulation parameters
- Real-time packet state visualization
- Sliding window demonstration
- Packet loss simulation
- Detailed logging system
- Educational protocol explanations

## Requirements

- Python 3.8+
- Streamlit
- Plotly
- NumPy
- Pandas

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd transport-mechanism
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the Streamlit app:
```bash
streamlit run app.py
```

2. Open your web browser and navigate to the URL shown in the terminal (typically http://localhost:8501)

3. Use the sidebar to:
   - Select a protocol
   - Adjust simulation parameters
   - Start/Stop the simulation

4. Watch the packet transmission visualization and logs in real-time

## Protocol Descriptions

### Stop-and-Wait
- Simplest flow control protocol
- Sends one packet at a time
- Waits for acknowledgment before sending next packet
- Suitable for understanding basic flow control concepts

### Go-Back-N
- Uses sliding window mechanism
- Can send multiple packets without waiting for acknowledgment
- If packet N is lost, retransmits all packets from N onwards
- More efficient than Stop-and-Wait for high-bandwidth networks

### Selective Repeat
- Advanced sliding window protocol
- Only retransmits lost packets
- Most efficient of the three protocols
- Requires receiver buffering for out-of-order packets

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## License

This project is licensed under the MIT License - see the LICENSE file for details. 
