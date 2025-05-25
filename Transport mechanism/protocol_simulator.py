import random
from enum import Enum
from dataclasses import dataclass
from typing import List, Dict, Optional
import time

class PacketState(Enum):
    WAITING = "waiting"
    IN_TRANSIT = "in_transit"
    RECEIVED = "received"
    LOST = "lost"
    ACKED = "acked"
    DISCARDED = "discarded"  # New state for discarded packets in GBN

@dataclass
class Packet:
    id: int
    state: PacketState
    send_time: float
    ack_received: bool = False
    retransmission_count: int = 0
    timeout: float = 0  # Timeout for this packet

class BaseProtocol:
    def __init__(self, num_packets: int, packet_loss_prob: float, ack_timeout: float):
        self.num_packets = num_packets
        self.packet_loss_prob = packet_loss_prob
        self.ack_timeout = ack_timeout
        self.packets: List[Packet] = []
        self.current_time = time.time()
        self.base = 0  # Base for all protocols
        self.expected_seq_num = 0  # Expected sequence number for all protocols
        self.receiver_base = 0  # Receiver's base for all protocols
        self.initialize_packets()

    def initialize_packets(self):
        self.packets = [
            Packet(id=i, state=PacketState.WAITING, send_time=0)
            for i in range(self.num_packets)
        ]

    def is_packet_lost(self) -> bool:
        return random.random() < self.packet_loss_prob

    def is_simulation_complete(self) -> bool:
        return all(packet.state == PacketState.ACKED for packet in self.packets)

    def step(self):
        raise NotImplementedError("Subclasses must implement step()")

class StopAndWait(BaseProtocol):
    def __init__(self, num_packets: int, packet_loss_prob: float, ack_timeout: float):
        super().__init__(num_packets, packet_loss_prob, ack_timeout)
        self.current_packet_idx = 0
        self.waiting_for_ack = False
        self.window_size = 1  # For visualization consistency

    def step(self):
        if self.current_packet_idx >= self.num_packets:
            return

        current_packet = self.packets[self.current_packet_idx]
        
        if current_packet.state == PacketState.WAITING and not self.waiting_for_ack:
            # Send packet
            current_packet.state = PacketState.IN_TRANSIT
            current_packet.send_time = time.time()
            self.waiting_for_ack = True
            
        elif current_packet.state == PacketState.IN_TRANSIT:
            if time.time() - current_packet.send_time > self.ack_timeout:
                if self.is_packet_lost():
                    # Packet lost, need to retransmit
                    current_packet.state = PacketState.LOST
                    current_packet.retransmission_count += 1
                    self.waiting_for_ack = False
                else:
                    # Packet received successfully
                    current_packet.state = PacketState.RECEIVED
                    current_packet.ack_received = True
                    
        elif current_packet.state == PacketState.LOST:
            # Retransmit lost packet
            current_packet.state = PacketState.WAITING
            
        elif current_packet.state == PacketState.RECEIVED and current_packet.ack_received:
            # Move to next packet
            current_packet.state = PacketState.ACKED
            self.current_packet_idx += 1
            self.waiting_for_ack = False
            self.base = self.current_packet_idx
            self.expected_seq_num = self.current_packet_idx
            self.receiver_base = self.current_packet_idx

class GoBackN(BaseProtocol):
    def __init__(self, num_packets: int, window_size: int, packet_loss_prob: float, ack_timeout: float):
        super().__init__(num_packets, packet_loss_prob, ack_timeout)
        self.window_size = window_size
        self.base = 0  # First unacked packet
        self.next_seq_num = 0  # Next packet to send
        self.expected_seq_num = 0  # Expected packet at receiver
        self.last_sent_packet = -1  # Track the last sent packet
        self.cumulative_ack = -1  # Last packet that was cumulatively acknowledged

    def handle_packet_loss(self, lost_packet_idx: int):
        """Handle packet loss by going back N packets from last sent packet"""
        # Mark packets from lost packet onwards as waiting
        for i in range(lost_packet_idx, self.next_seq_num):
            if self.packets[i].state != PacketState.ACKED:
                self.packets[i].state = PacketState.WAITING
                self.packets[i].retransmission_count += 1
        
        # Reset next_seq_num to the lost packet
        self.next_seq_num = lost_packet_idx
        # Update expected sequence number at receiver
        self.expected_seq_num = lost_packet_idx

    def handle_receiver_behavior(self, packet_idx: int):
        """Handle receiver's behavior for packet acceptance/rejection"""
        if packet_idx == self.expected_seq_num:
            # Accept packet and move expected sequence number
            self.packets[packet_idx].state = PacketState.RECEIVED
            self.packets[packet_idx].ack_received = True
            self.expected_seq_num += 1
            self.cumulative_ack = packet_idx
            
            # Move base if this was the oldest unacked packet
            while (self.base < self.num_packets and 
                   self.packets[self.base].state == PacketState.RECEIVED):
                self.packets[self.base].state = PacketState.ACKED
                self.base += 1
        else:
            # Discard out-of-order packets
            self.packets[packet_idx].state = PacketState.DISCARDED

    def step(self):
        current_time = time.time()

        # Send packets within window
        while (self.next_seq_num < self.base + self.window_size and 
               self.next_seq_num < self.num_packets):
            if self.packets[self.next_seq_num].state == PacketState.WAITING:
                self.packets[self.next_seq_num].state = PacketState.IN_TRANSIT
                self.packets[self.next_seq_num].send_time = current_time
                self.packets[self.next_seq_num].timeout = current_time + self.ack_timeout
                self.last_sent_packet = self.next_seq_num
                self.next_seq_num += 1

        # Process packets in transit
        for i in range(self.base, min(self.next_seq_num, self.num_packets)):
            packet = self.packets[i]
            
            if packet.state == PacketState.IN_TRANSIT:
                if current_time - packet.send_time > self.ack_timeout:
                    if self.is_packet_lost():
                        # Packet is lost, trigger Go-Back-N
                        packet.state = PacketState.LOST
                        self.handle_packet_loss(i)
                    else:
                        # Packet reached receiver
                        self.handle_receiver_behavior(i)
            
            elif packet.state == PacketState.DISCARDED:
                # Reset discarded packets to waiting state
                packet.state = PacketState.WAITING

class SelectiveRepeat(BaseProtocol):
    def __init__(self, num_packets: int, window_size: int, packet_loss_prob: float, ack_timeout: float):
        super().__init__(num_packets, packet_loss_prob, ack_timeout)
        self.window_size = window_size
        self.base = 0
        self.next_seq_num = 0
        self.receiver_base = 0
        self.received_buffer: Dict[int, bool] = {}

    def step(self):
        # Send packets within window
        while (self.next_seq_num < self.base + self.window_size and 
               self.next_seq_num < self.num_packets):
            if self.packets[self.next_seq_num].state == PacketState.WAITING:
                self.packets[self.next_seq_num].state = PacketState.IN_TRANSIT
                self.packets[self.next_seq_num].send_time = time.time()
                self.next_seq_num += 1

        # Process packets in transit
        for i in range(self.base, min(self.base + self.window_size, self.num_packets)):
            packet = self.packets[i]
            
            if packet.state == PacketState.IN_TRANSIT:
                if time.time() - packet.send_time > self.ack_timeout:
                    if self.is_packet_lost():
                        # Only this packet needs to be retransmitted
                        packet.state = PacketState.LOST
                        packet.retransmission_count += 1
                    else:
                        # Packet received and buffered
                        packet.state = PacketState.RECEIVED
                        packet.ack_received = True
                        self.received_buffer[i] = True
                        
                        # Check if we can move the receiver's window
                        while self.receiver_base in self.received_buffer:
                            self.packets[self.receiver_base].state = PacketState.ACKED
                            self.receiver_base += 1
                            
                        # Move sender's window if possible
                        while (self.base < self.num_packets and 
                               self.packets[self.base].state == PacketState.ACKED):
                            self.base += 1
                        
            elif packet.state == PacketState.LOST:
                packet.state = PacketState.WAITING 