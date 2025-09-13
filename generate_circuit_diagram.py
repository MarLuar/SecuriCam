#!/usr/bin/env python3
"""
ESP32 Security System Circuit Diagram Generator
Creates a professional PNG circuit diagram with clean wire routing
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
import numpy as np

def create_circuit_diagram():
    # Create figure and axis
    fig, ax = plt.subplots(1, 1, figsize=(16, 12))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 80)
    ax.set_aspect('equal')
    
    # Remove axes
    ax.axis('off')
    
    # Colors
    colors = {
        'board': '#2E8B57',      # Sea Green
        'component': '#4169E1',   # Royal Blue
        'wire_power': '#FF0000',  # Red
        'wire_ground': '#000000', # Black
        'wire_signal': '#FFD700', # Gold
        'text': '#000000',        # Black
        'power_rail': '#FF6B6B',  # Light Red
        'ground_rail': '#333333', # Dark Gray
        'background': '#F0F8FF'   # Alice Blue
    }
    
    # Set background
    ax.add_patch(Rectangle((0, 0), 100, 80, facecolor=colors['background'], alpha=0.3))
    
    # Title
    ax.text(50, 75, 'ESP32-CAM Security System Circuit Diagram', 
            fontsize=18, fontweight='bold', ha='center', va='center')
    
    # ESP32-CAM Board (center-left)
    esp32_x, esp32_y = 25, 40
    esp32_width, esp32_height = 20, 25
    
    # Main ESP32-CAM board
    esp32_board = FancyBboxPatch(
        (esp32_x, esp32_y), esp32_width, esp32_height,
        boxstyle="round,pad=0.5",
        facecolor=colors['board'],
        edgecolor='black',
        linewidth=2
    )
    ax.add_patch(esp32_board)
    
    # ESP32-CAM label
    ax.text(esp32_x + esp32_width/2, esp32_y + esp32_height - 3, 'ESP32-CAM', 
            fontsize=12, fontweight='bold', ha='center', va='center', color='white')
    ax.text(esp32_x + esp32_width/2, esp32_y + esp32_height - 6, '(AI Thinker)', 
            fontsize=10, ha='center', va='center', color='white')
    
    # Camera module on ESP32-CAM
    camera_x, camera_y = esp32_x + 2, esp32_y + esp32_height - 10
    camera = Rectangle((camera_x, camera_y), 16, 6, facecolor='black', edgecolor='gray')
    ax.add_patch(camera)
    ax.text(camera_x + 8, camera_y + 3, 'CAMERA', fontsize=8, ha='center', va='center', color='white')
    
    # SD Card slot
    sd_x, sd_y = esp32_x + esp32_width - 8, esp32_y + 2
    sd_card = Rectangle((sd_x, sd_y), 6, 4, facecolor='#8B4513', edgecolor='black')
    ax.add_patch(sd_card)
    ax.text(sd_x + 3, sd_y + 2, 'SD', fontsize=8, ha='center', va='center', color='white')
    
    # GPIO pins on ESP32-CAM
    pin_positions = [
        # Left side pins
        (esp32_x - 1, esp32_y + 5, 'GND', 'left'),
        (esp32_x - 1, esp32_y + 8, '5V', 'left'),
        (esp32_x - 1, esp32_y + 11, '3.3V', 'left'),
        (esp32_x - 1, esp32_y + 14, 'GPIO 12', 'left'),
        (esp32_x - 1, esp32_y + 17, 'GPIO 14', 'left'),
        (esp32_x - 1, esp32_y + 20, 'GPIO 4', 'left'),
        # Right side pins (camera pins)
        (esp32_x + esp32_width + 1, esp32_y + 5, 'GPIO 0', 'right'),
        (esp32_x + esp32_width + 1, esp32_y + 8, 'GPIO 26', 'right'),
        (esp32_x + esp32_width + 1, esp32_y + 11, 'GPIO 27', 'right'),
    ]
    
    # Draw GPIO pins
    for x, y, label, side in pin_positions:
        # Pin circle
        pin = Circle((x, y), 0.8, facecolor='gold', edgecolor='black')
        ax.add_patch(pin)
        
        # Pin label
        if side == 'left':
            ax.text(x - 3, y, label, fontsize=8, ha='right', va='center', fontweight='bold')
        else:
            ax.text(x + 3, y, label, fontsize=8, ha='left', va='center', fontweight='bold')
    
    # PIR Sensor (top-right)
    pir_x, pir_y = 65, 55
    pir_width, pir_height = 15, 12
    
    pir_sensor = FancyBboxPatch(
        (pir_x, pir_y), pir_width, pir_height,
        boxstyle="round,pad=0.5",
        facecolor=colors['component'],
        edgecolor='black',
        linewidth=2
    )
    ax.add_patch(pir_sensor)
    
    # PIR sensor label
    ax.text(pir_x + pir_width/2, pir_y + pir_height - 3, 'PIR SENSOR', 
            fontsize=10, fontweight='bold', ha='center', va='center', color='white')
    ax.text(pir_x + pir_width/2, pir_y + pir_height - 6, 'HC-SR501', 
            fontsize=8, ha='center', va='center', color='white')
    
    # PIR pins
    pir_pins = [
        (pir_x - 1, pir_y + 3, 'VCC', colors['wire_power']),
        (pir_x - 1, pir_y + 6, 'GND', colors['wire_ground']),
        (pir_x - 1, pir_y + 9, 'OUT', colors['wire_signal'])
    ]
    
    for x, y, label, color in pir_pins:
        pin = Circle((x, y), 0.8, facecolor=color, edgecolor='black')
        ax.add_patch(pin)
        ax.text(x - 3, y, label, fontsize=8, ha='right', va='center', fontweight='bold')
    
    # Buzzer (bottom-right)
    buzzer_x, buzzer_y = 70, 20
    buzzer_radius = 6
    
    buzzer = Circle((buzzer_x, buzzer_y), buzzer_radius, 
                   facecolor=colors['component'], edgecolor='black', linewidth=2)
    ax.add_patch(buzzer)
    
    ax.text(buzzer_x, buzzer_y + 2, 'BUZZER', fontsize=10, fontweight='bold', 
            ha='center', va='center', color='white')
    ax.text(buzzer_x, buzzer_y - 2, 'ACTIVE', fontsize=8, 
            ha='center', va='center', color='white')
    
    # Buzzer pins
    buzzer_plus = Circle((buzzer_x - 3, buzzer_y - 8), 0.8, 
                        facecolor=colors['wire_power'], edgecolor='black')
    buzzer_minus = Circle((buzzer_x + 3, buzzer_y - 8), 0.8, 
                         facecolor=colors['wire_ground'], edgecolor='black')
    ax.add_patch(buzzer_plus)
    ax.add_patch(buzzer_minus)
    
    ax.text(buzzer_x - 3, buzzer_y - 11, '+', fontsize=10, fontweight='bold', ha='center', va='center')
    ax.text(buzzer_x + 3, buzzer_y - 11, '-', fontsize=10, fontweight='bold', ha='center', va='center')
    
    # Power Supply (top-left)
    psu_x, psu_y = 5, 60
    psu = FancyBboxPatch(
        (psu_x, psu_y), 12, 8,
        boxstyle="round,pad=0.5",
        facecolor='#FF6B6B',
        edgecolor='black',
        linewidth=2
    )
    ax.add_patch(psu)
    
    ax.text(psu_x + 6, psu_y + 5, 'POWER', fontsize=10, fontweight='bold', ha='center', va='center')
    ax.text(psu_x + 6, psu_y + 2, '5V 2A', fontsize=8, ha='center', va='center')
    
    # Power rails
    # +5V rail (top)
    power_rail_y = 70
    ax.plot([5, 90], [power_rail_y, power_rail_y], color=colors['power_rail'], linewidth=4)
    ax.text(2, power_rail_y, '+5V', fontsize=10, fontweight='bold', ha='right', va='center', color=colors['power_rail'])
    
    # Ground rail (bottom)
    ground_rail_y = 10
    ax.plot([5, 90], [ground_rail_y, ground_rail_y], color=colors['ground_rail'], linewidth=4)
    ax.text(2, ground_rail_y, 'GND', fontsize=10, fontweight='bold', ha='right', va='center', color=colors['ground_rail'])
    
    # Wire connections with clean routing
    
    # Power connections (red wires)
    # PSU to power rail
    ax.plot([psu_x + 6, psu_x + 6], [psu_y, power_rail_y], color=colors['wire_power'], linewidth=2)
    
    # Power rail to ESP32 5V
    esp32_5v_x = esp32_x - 1
    esp32_5v_y = esp32_y + 8
    ax.plot([esp32_5v_x - 5, esp32_5v_x], [power_rail_y, power_rail_y], color=colors['wire_power'], linewidth=2)
    ax.plot([esp32_5v_x - 5, esp32_5v_x - 5], [power_rail_y, esp32_5v_y], color=colors['wire_power'], linewidth=2)
    ax.plot([esp32_5v_x - 5, esp32_5v_x], [esp32_5v_y, esp32_5v_y], color=colors['wire_power'], linewidth=2)
    
    # Power rail to PIR VCC
    pir_vcc_x = pir_x - 1
    pir_vcc_y = pir_y + 3
    ax.plot([pir_vcc_x, 85], [pir_vcc_y, pir_vcc_y], color=colors['wire_power'], linewidth=2)
    ax.plot([85, 85], [pir_vcc_y, power_rail_y], color=colors['wire_power'], linewidth=2)
    
    # Ground connections (black wires)
    # PSU to ground rail
    ax.plot([psu_x + 9, psu_x + 9], [psu_y, ground_rail_y], color=colors['wire_ground'], linewidth=2)
    
    # Ground rail to ESP32 GND
    esp32_gnd_x = esp32_x - 1
    esp32_gnd_y = esp32_y + 5
    ax.plot([esp32_gnd_x - 8, esp32_gnd_x], [ground_rail_y, ground_rail_y], color=colors['wire_ground'], linewidth=2)
    ax.plot([esp32_gnd_x - 8, esp32_gnd_x - 8], [ground_rail_y, esp32_gnd_y], color=colors['wire_ground'], linewidth=2)
    ax.plot([esp32_gnd_x - 8, esp32_gnd_x], [esp32_gnd_y, esp32_gnd_y], color=colors['wire_ground'], linewidth=2)
    
    # Ground rail to PIR GND
    pir_gnd_x = pir_x - 1
    pir_gnd_y = pir_y + 6
    ax.plot([pir_gnd_x, 88], [pir_gnd_y, pir_gnd_y], color=colors['wire_ground'], linewidth=2)
    ax.plot([88, 88], [pir_gnd_y, ground_rail_y], color=colors['wire_ground'], linewidth=2)
    
    # Ground rail to Buzzer negative
    buzzer_gnd_x = buzzer_x + 3
    buzzer_gnd_y = buzzer_y - 8
    ax.plot([buzzer_gnd_x, buzzer_gnd_x], [buzzer_gnd_y, ground_rail_y], color=colors['wire_ground'], linewidth=2)
    
    # Signal connections (yellow wires)
    # PIR OUT to ESP32 GPIO 12
    pir_out_x = pir_x - 1
    pir_out_y = pir_y + 9
    esp32_gpio12_x = esp32_x - 1
    esp32_gpio12_y = esp32_y + 14
    
    # Route with clean path
    mid_x = (pir_out_x + esp32_gpio12_x) / 2
    ax.plot([pir_out_x, mid_x], [pir_out_y, pir_out_y], color=colors['wire_signal'], linewidth=2)
    ax.plot([mid_x, mid_x], [pir_out_y, esp32_gpio12_y], color=colors['wire_signal'], linewidth=2)
    ax.plot([mid_x, esp32_gpio12_x], [esp32_gpio12_y, esp32_gpio12_y], color=colors['wire_signal'], linewidth=2)
    
    # ESP32 GPIO 14 to Buzzer positive
    esp32_gpio14_x = esp32_x - 1
    esp32_gpio14_y = esp32_y + 17
    buzzer_pos_x = buzzer_x - 3
    buzzer_pos_y = buzzer_y - 8
    
    # Route with clean path
    ax.plot([esp32_gpio14_x, esp32_gpio14_x - 10], [esp32_gpio14_y, esp32_gpio14_y], color=colors['wire_signal'], linewidth=2)
    ax.plot([esp32_gpio14_x - 10, esp32_gpio14_x - 10], [esp32_gpio14_y, buzzer_pos_y], color=colors['wire_signal'], linewidth=2)
    ax.plot([esp32_gpio14_x - 10, buzzer_pos_x], [buzzer_pos_y, buzzer_pos_y], color=colors['wire_signal'], linewidth=2)
    
    # LED indication (built-in)
    led_x, led_y = esp32_x + 2, esp32_y + 2
    led = Circle((led_x, led_y), 1.5, facecolor='yellow', edgecolor='black')
    ax.add_patch(led)
    ax.text(led_x + 4, led_y, 'LED (GPIO 4)', fontsize=8, ha='left', va='center')
    
    # Component labels and annotations
    ax.text(5, 5, 'Components:', fontsize=12, fontweight='bold')
    ax.text(5, 2, '• ESP32-CAM (AI Thinker) - Main Controller', fontsize=9)
    ax.text(35, 5, '• PIR Sensor HC-SR501 - Motion Detection', fontsize=9)
    ax.text(35, 2, '• Active Buzzer - Audio Alerts', fontsize=9)
    
    # Wire legend
    ax.text(85, 5, 'Wires:', fontsize=10, fontweight='bold')
    ax.plot([85, 87], [3, 3], color=colors['wire_power'], linewidth=3)
    ax.text(88, 3, 'Power (+5V)', fontsize=8, va='center')
    ax.plot([85, 87], [1.5, 1.5], color=colors['wire_ground'], linewidth=3)
    ax.text(88, 1.5, 'Ground', fontsize=8, va='center')
    ax.plot([85, 87], [0, 0], color=colors['wire_signal'], linewidth=3)
    ax.text(88, 0, 'Signal', fontsize=8, va='center')
    
    # Key pin assignments
    ax.text(5, 50, 'Key Connections:', fontsize=12, fontweight='bold')
    ax.text(5, 47, '• PIR OUT → GPIO 12 (Motion Input)', fontsize=10)
    ax.text(5, 44, '• Buzzer + → GPIO 14 (Audio Output)', fontsize=10)
    ax.text(5, 41, '• Flash LED → GPIO 4 (Built-in)', fontsize=10)
    ax.text(5, 38, '• Camera → Multiple GPIOs (Built-in)', fontsize=10)
    ax.text(5, 35, '• SD Card → SPI Interface (Built-in)', fontsize=10)
    
    # System features
    ax.text(5, 30, 'System Features:', fontsize=12, fontweight='bold')
    ax.text(5, 27, '• Automatic motion detection via PIR sensor', fontsize=10)
    ax.text(5, 24, '• Video recording to SD card (MJPEG format)', fontsize=10)
    ax.text(5, 21, '• WiFi connectivity for notifications', fontsize=10)
    ax.text(5, 18, '• Telegram messaging integration', fontsize=10)
    ax.text(5, 15, '• Web interface and mobile app support', fontsize=10)
    
    plt.tight_layout()
    
    # Save as high-quality PNG
    output_file = '/home/koogs/Documents/esp32-security-system/ESP32_Security_Circuit_Diagram.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    
    print(f"Circuit diagram saved as: {output_file}")
    return output_file

if __name__ == "__main__":
    create_circuit_diagram()
    plt.show()
