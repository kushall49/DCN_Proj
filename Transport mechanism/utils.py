import plotly.graph_objects as go
from typing import Optional, Any
import numpy as np
from protocol_simulator import PacketState

def create_protocol_explanation(protocol_type: str) -> str:
    explanations = {
        "Stop-and-Wait": """
        ### Stop-and-Wait Protocol
        - Sends one packet at a time
        - Waits for acknowledgment before sending next packet
        - Simple but inefficient for high-latency networks
        - Useful for understanding basic flow control
        """,
        
        "Go-Back-N": """
        ### Go-Back-N Protocol
        - Uses sliding window to send multiple packets
        - If packet N is lost, retransmits all packets from N onwards
        - More efficient than Stop-and-Wait
        - Receiver only accepts packets in order
        """,
        
        "Selective Repeat": """
        ### Selective Repeat Protocol
        - Uses sliding window like Go-Back-N
        - Only retransmits lost packets
        - Most efficient of the three protocols
        - Requires receiver buffering for out-of-order packets
        """
    }
    return explanations.get(protocol_type, "Protocol explanation not available")

def create_packet_visualization(protocol: Optional[Any], protocol_type: str) -> go.Figure:
    if protocol is None:
        # Create empty visualization
        fig = go.Figure()
        fig.add_annotation(
            text="Start the simulation to see packet transmission",
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False
        )
        fig.update_layout(height=400)
        return fig

    # Create main figure with subplots for sender and receiver
    fig = go.Figure()

    # Define colors for different packet states
    colors = {
        "WAITING": "lightgrey",
        "IN_TRANSIT": "yellow",
        "RECEIVED": "lightblue",
        "LOST": "red",
        "ACKED": "green"
    }

    # Calculate vertical positions for sender and receiver
    sender_y = 0.7
    receiver_y = 0.3
    packet_height = 0.15
    packet_width = 0.8
    side_padding = 0.05  # Small padding for sides
    vert_padding = 0.03  # Small padding for top and bottom

    # Add sender and receiver labels
    fig.add_annotation(
        x=-0.5,
        y=sender_y,
        text="Sender",
        showarrow=False,
        font=dict(size=12)
    )
    fig.add_annotation(
        x=-0.5,
        y=receiver_y,
        text="Receiver",
        showarrow=False,
        font=dict(size=12)
    )

    # Add packets at sender
    for i, packet in enumerate(protocol.packets):
        # Sender's packet
        fig.add_shape(
            type="rect",
            x0=i,
            y0=sender_y - packet_height/2,
            x1=i + packet_width,
            y1=sender_y + packet_height/2,
            fillcolor=colors[packet.state.name],
            line=dict(color="black", width=1),
            layer="below"
        )
        
        # Packet ID at sender
        fig.add_annotation(
            x=i + packet_width/2,
            y=sender_y,
            text=f"P{packet.id}",
            showarrow=False,
            font=dict(size=10)
        )

        # Show packet at receiver if it's received or ACKed
        if packet.state in [PacketState.RECEIVED, PacketState.ACKED]:
            fig.add_shape(
                type="rect",
                x0=i,
                y0=receiver_y - packet_height/2,
                x1=i + packet_width,
                y1=receiver_y + packet_height/2,
                fillcolor=colors[packet.state.name],
                line=dict(color="black", width=1),
                layer="below"
            )
            fig.add_annotation(
                x=i + packet_width/2,
                y=receiver_y,
                text=f"P{packet.id}",
                showarrow=False,
                font=dict(size=10)
            )

        # Show ACK arrows for received/ACKed packets
        if packet.state == PacketState.ACKED:
            fig.add_shape(
                type="line",
                x0=i + packet_width/2,
                y0=receiver_y + packet_height/2,
                x1=i + packet_width/2,
                y1=sender_y - packet_height/2,
                line=dict(color="green", width=2, dash="dot"),
                layer="below"
            )
            fig.add_annotation(
                x=i + packet_width/2,
                y=(sender_y + receiver_y)/2,
                text="ACK",
                showarrow=False,
                font=dict(size=8, color="green")
            )

    # Add protocol-specific visualizations
    if protocol_type == "Stop-and-Wait":
        current_idx = protocol.current_packet_idx
        if current_idx < protocol.num_packets:
            # Highlight current packet with both side and vertical padding
            fig.add_shape(
                type="rect",
                x0=current_idx - side_padding,
                y0=sender_y - packet_height/2 - vert_padding,  # Add vertical padding
                x1=current_idx + packet_width + side_padding,
                y1=sender_y + packet_height/2 + vert_padding,  # Add vertical padding
                line=dict(color="blue", width=2, dash="dash"),
                fillcolor="rgba(0,0,0,0)"
            )
            fig.add_annotation(
                x=current_idx + packet_width/2,
                y=sender_y + packet_height/2 + vert_padding + 0.05,
                text="Current Packet",
                showarrow=False,
                font=dict(size=10, color="blue")
            )

    elif protocol_type in ["Go-Back-N", "Selective Repeat"]:
        # Add sender's window with both side and vertical padding
        window_start = protocol.base
        window_size = min(protocol.window_size, protocol.num_packets - window_start)
        
        fig.add_shape(
            type="rect",
            x0=window_start - side_padding,
            y0=sender_y - packet_height/2 - vert_padding,  # Add vertical padding
            x1=window_start + (window_size * packet_width) + side_padding,
            y1=sender_y + packet_height/2 + vert_padding,  # Add vertical padding
            line=dict(color="blue", width=2, dash="dash"),
            fillcolor="rgba(0,0,0,0)"
        )
        fig.add_annotation(
            x=window_start + (window_size * packet_width/2),
            y=sender_y + packet_height/2 + vert_padding + 0.05,
            text="Sender Window",
            showarrow=False,
            font=dict(size=10, color="blue")
        )

        # Add receiver's window with both side and vertical padding
        receiver_window_size = 1 if protocol_type == "Go-Back-N" else protocol.window_size
        receiver_base = protocol.expected_seq_num if protocol_type == "Go-Back-N" else protocol.receiver_base
        receiver_window_size = min(receiver_window_size, protocol.num_packets - receiver_base)
        
        fig.add_shape(
            type="rect",
            x0=receiver_base - side_padding,
            y0=receiver_y - packet_height/2 - vert_padding,  # Add vertical padding
            x1=receiver_base + (receiver_window_size * packet_width) + side_padding,
            y1=receiver_y + packet_height/2 + vert_padding,  # Add vertical padding
            line=dict(color="purple", width=2, dash="dash"),
            fillcolor="rgba(0,0,0,0)"
        )
        fig.add_annotation(
            x=receiver_base + (receiver_window_size * packet_width/2),
            y=receiver_y - packet_height/2 - vert_padding - 0.05,
            text="Receiver Window",
            showarrow=False,
            font=dict(size=10, color="purple")
        )

    # Update layout
    fig.update_layout(
        showlegend=False,
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            range=[-1, len(protocol.packets)+1]
        ),
        yaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False,
            range=[0, 1]
        ),
        height=500,
        margin=dict(l=50, r=20, t=40, b=20),
        title=dict(
            text=f"Protocol: {protocol_type}",
            x=0.5,
            y=0.95
        )
    )

    # Add legend for packet states
    legend_x = -0.9
    legend_y = 0.9
    for state, color in colors.items():
        fig.add_shape(
            type="rect",
            x0=legend_x,
            y0=legend_y - 0.03,
            x1=legend_x + 0.2,
            y1=legend_y + 0.03,
            fillcolor=color,
            line=dict(color="black", width=1)
        )
        fig.add_annotation(
            x=legend_x + 0.3,
            y=legend_y,
            text=state.capitalize(),
            showarrow=False,
            xanchor="left",
            font=dict(size=8)
        )
        legend_y -= 0.1

    return fig 