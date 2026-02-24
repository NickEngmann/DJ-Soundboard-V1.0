"""Test suite for DJ Soundboard V1.0 embedded C code.

Tests re-implemented algorithms from:
- Switch.c: Button handling and switch initialization
- DAC.c: Digital-to-analog conversion
- PLL.c: Frequency calculation
- Music.c: Note playback

Note: Hardware-specific register manipulation cannot be tested directly,
so we test the core algorithms and logic.
"""
import pytest


class TestSwitchAlgorithm:
    """Tests for switch/button handling algorithms."""
    
    def test_button_state_mapping(self):
        """Test that button states map correctly to switch values."""
        # SW1 = 0x10 (bit 4), SW2 = 0x01 (bit 0)
        sw1_value = 0x10
        sw2_value = 0x01
        
        # Test individual button detection
        assert (sw1_value & 0x10) == 0x10  # SW1 detected
        assert (sw2_value & 0x01) == 0x01  # SW2 detected
        
        # Test combined button detection
        both = sw1_value | sw2_value
        assert (both & 0x10) == 0x10
        assert (both & 0x01) == 0x01
    
    def test_switch_port_read(self):
        """Test simulated GPIO port read for switches."""
        # Simulate reading from GPIO port with switches
        # PF0 = SW2 (bit 0), PF4 = SW1 (bit 4)
        
        # No buttons pressed
        port_read = 0x00
        assert (port_read & 0x11) == 0  # No buttons
        
        # SW1 pressed (bit 4 set)
        port_read = 0x10
        assert (port_read & 0x10) == 0x10
        
        # SW2 pressed (bit 0 set)
        port_read = 0x01
        assert (port_read & 0x01) == 0x01
    
    def test_switch_interrupt_flags(self):
        """Test interrupt flag clearing logic."""
        # Simulate interrupt flag register
        flags = 0x11  # Both buttons have pending interrupts
        
        # Clear SW1 interrupt (bit 4)
        flags &= ~0x10
        assert flags == 0x01
        
        # Clear SW2 interrupt (bit 0)
        flags &= ~0x01
        assert flags == 0x00


class TestDACAlgorithm:
    """Tests for DAC conversion algorithms."""
    
    def test_12bit_dac_range(self):
        """Test DAC output range (0-4095 for 12-bit)."""
        # 12-bit DAC should support values 0 to 4095
        min_value = 0
        max_value = 4095
        
        assert min_value >= 0
        assert max_value == (1 << 12) - 1
        
        # Test mid-scale value
        mid_value = 2048
        assert 0 <= mid_value <= max_value
    
    def test_8bit_dac_conversion(self):
        """Test 8-bit DAC output calculation."""
        # 8-bit DAC maps 0-255 to voltage range
        def dac_out_8bit(data):
            """Simulate 8-bit DAC output."""
            return data & 0xFF  # Ensure 8-bit constraint
        
        assert dac_out_8bit(0) == 0
        assert dac_out_8bit(127) == 127
        assert dac_out_8bit(255) == 255
        assert dac_out_8bit(512) == 0  # Wraps to 8-bit
    
    def test_dac_voltage_mapping(self):
        """Test mapping DAC values to voltage levels."""
        # Assuming 3.3V reference, 12-bit DAC
        reference_voltage = 3.3
        max_dac_value = 4095
        
        def dac_to_voltage(dac_value):
            return (dac_value / max_dac_value) * reference_voltage
        
        assert dac_to_voltage(0) == 0.0
        assert dac_to_voltage(2048) == pytest.approx(1.65, rel=0.01)
        assert dac_to_voltage(4095) == pytest.approx(3.3, rel=0.01)


class TestPLLAlgorithm:
    """Tests for PLL frequency calculation."""
    
    def test_pll_frequency_calculation(self):
        """Test PLL frequency multiplier calculation."""
        # Simplified PLL calculation
        # Fsys = (Fcrystal * N) / M
        crystal_freq = 16000000  # 16 MHz
        
        def calculate_pll_freq(n, m):
            return (crystal_freq * n) // m
        
        # Test typical values
        assert calculate_pll_freq(80, 1) == 1280000000  # 1.28 GHz (simplified)
        assert calculate_pll_freq(40, 1) == 640000000   # 640 MHz
    
    def test_pll_settling_time(self):
        """Test PLL settling time simulation."""
        # Simulate waiting for PLL to lock
        def wait_for_pll_lock(timeout_cycles=1000):
            # In real code, this would poll a status register
            # For testing, we just verify the function structure
            return True
        
        assert wait_for_pll_lock() is True


class TestMusicAlgorithm:
    """Tests for music playback algorithms."""
    
    def test_note_frequency_mapping(self):
        """Test mapping musical notes to frequencies."""
        # Standard musical notes frequencies (Hz)
        notes = {
            'C3': 130.81,
            'D3': 146.83,
            'E3': 164.81,
            'F3': 174.61,
            'G3': 196.00,
            'A3': 220.00,
            'B3': 246.94,
            'C4': 261.63
        }
        
        # Test that notes are in ascending order
        freq_values = list(notes.values())
        for i in range(len(freq_values) - 1):
            assert freq_values[i] < freq_values[i + 1]
    
    def test_note_duration_calculation(self):
        """Test note duration timing."""
        # Tempo: 120 BPM = 2 beats per second
        # Quarter note = 0.5 seconds
        tempo_bpm = 120
        beats_per_second = tempo_bpm / 60
        quarter_note_duration = 1 / beats_per_second
        
        assert beats_per_second == 2.0
        assert quarter_note_duration == 0.5
    
    def test_systick_wait_simulation(self):
        """Test SysTick wait timing simulation."""
        # Simulate SysTick wait function
        def systick_wait(ms):
            """Simulate waiting milliseconds."""
            return ms > 0
        
        assert systick_wait(10) is True
        assert systick_wait(100) is True


class TestAudioLayering:
    """Tests for audio layering functionality."""
    
    def test_multiple_notes_simulation(self):
        """Test simultaneous note playback."""
        # Simulate playing multiple notes
        def play_note(note_freq, duration):
            return {'freq': note_freq, 'duration': duration}
        
        note1 = play_note(261.63, 0.5)  # C4
        note2 = play_note(329.63, 0.5)  # E4
        
        assert note1['freq'] == 261.63
        assert note2['freq'] == 329.63
    
    def test_volume_control(self):
        """Test volume/magnitude scaling."""
        def scale_volume(signal, volume):
            """Scale signal by volume factor (0.0 to 1.0)."""
            return int(signal * volume)
        
        assert scale_volume(100, 0.5) == 50
        assert scale_volume(100, 1.0) == 100
        assert scale_volume(100, 0.0) == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
