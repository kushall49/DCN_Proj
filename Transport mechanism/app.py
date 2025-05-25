import streamlit as st
import numpy as np
import time
from datetime import datetime
import plotly.graph_objects as go
from protocol_simulator import StopAndWait, GoBackN, SelectiveRepeat
from utils import create_packet_visualization, create_protocol_explanation

# Set page config
st.set_page_config(
    page_title="Transport Layer Protocol Simulator",
    page_icon="🔄",
    layout="wide"
)

# Initialize session state variables if they don't exist
if 'simulation_running' not in st.session_state:
    st.session_state.simulation_running = False
if 'log_messages' not in st.session_state:
    st.session_state.log_messages = []
if 'current_protocol' not in st.session_state:
    st.session_state.current_protocol = None
if 'packet_states' not in st.session_state:
    st.session_state.packet_states = []

def add_log_message(message):
    timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    st.session_state.log_messages.append(f"[{timestamp}] {message}")

def main():
    st.title("Transport Layer Protocol Simulator 🔄")
    
    # Sidebar configuration
    with st.sidebar:
        st.header("Protocol Configuration")
        
        protocol_type = st.selectbox(
            "Select Protocol",
            ["Stop-and-Wait", "Go-Back-N", "Selective Repeat"]
        )
        
        # Display protocol explanation
        st.markdown("---")
        st.markdown(create_protocol_explanation(protocol_type))
        
        # Protocol parameters
        num_packets = st.slider("Number of Packets", 5, 20, 10)
        packet_loss_prob = st.slider("Packet Loss Probability (%)", 0, 30, 10) / 100
        ack_timeout = st.slider("ACK Timeout (seconds)", 1, 5, 2)
        
        # Window size for GBN and SR
        window_size = 1
        if protocol_type in ["Go-Back-N", "Selective Repeat"]:
            window_size = st.slider("Window Size", 2, 5, 3)
        
        start_button = st.button("Start Simulation" if not st.session_state.simulation_running else "Stop Simulation")
        
        if start_button:
            st.session_state.simulation_running = not st.session_state.simulation_running
            if st.session_state.simulation_running:
                # Initialize protocol
                if protocol_type == "Stop-and-Wait":
                    st.session_state.current_protocol = StopAndWait(num_packets, packet_loss_prob, ack_timeout)
                elif protocol_type == "Go-Back-N":
                    st.session_state.current_protocol = GoBackN(num_packets, window_size, packet_loss_prob, ack_timeout)
                else:
                    st.session_state.current_protocol = SelectiveRepeat(num_packets, window_size, packet_loss_prob, ack_timeout)
                st.session_state.log_messages = []
                add_log_message(f"Started {protocol_type} protocol simulation")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Packet Transmission Visualization")
        fig = create_packet_visualization(
            st.session_state.current_protocol if st.session_state.simulation_running else None,
            protocol_type
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Simulation Log")
        log_container = st.container()
        
        # Display logs in reverse order (most recent first)
        for message in reversed(st.session_state.log_messages):
            log_container.text(message)
        
        if st.button("Download Log"):
            log_text = "\n".join(st.session_state.log_messages)
            st.download_button(
                label="Download Log File",
                data=log_text,
                file_name=f"simulation_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
    
    # Simulation loop
    if st.session_state.simulation_running and st.session_state.current_protocol:
        time.sleep(0.5)  # Add delay for visualization
        st.session_state.current_protocol.step()
        st.rerun()

if __name__ == "__main__":
    main() 