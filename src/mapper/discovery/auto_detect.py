"""Auto-detect interface and CIDR for local network discovery (FIX #3)."""
import subprocess
import re


def get_default_interface_and_cidr():
    """
    Detectuj domyślny interface i CIDR na lokalnym systemie.
    
    Zwraca tuple: (interface_name, cidr_string) lub (None, None) jeśli nie powiodło się.
    
    Uruchamia: `route -n get default` (macOS/BSD) lub `ip route show` (Linux)
    Następnie: `ifconfig <interface>` (macOS/BSD) lub `ip addr show <interface>` (Linux)
    
    Przykład: ('en0', '192.168.1.0/24')
    """
    try:
        # Try BSD/macOS first
        result = subprocess.run(['route', '-n', 'get', 'default'],
                              capture_output=True, text=True, timeout=5, shell=False)
        
        if result.returncode == 0:
            # macOS/BSD: "interface: en0"
            match = re.search(r'interface:\s+(\S+)', result.stdout)
            if match:
                interface = match.group(1)
                return _parse_interface_config_bsd(interface)
        
        # Fallback: Linux with `ip route show`
        result = subprocess.run(['ip', 'route', 'show'],
                              capture_output=True, text=True, timeout=5, shell=False)
        
        if result.returncode == 0:
            # Linux: "default via 192.168.1.1 dev eth0"
            match = re.search(r'default via .+ dev (\S+)', result.stdout)
            if match:
                interface = match.group(1)
                return _parse_interface_config_linux(interface)
    
    except Exception as e:
        print(f"Auto-detect failed: {e}")
    
    return None, None


def _parse_interface_config_bsd(interface):
    """Parse interface config on macOS/BSD using ifconfig."""
    try:
        result = subprocess.run(['ifconfig', interface],
                              capture_output=True, text=True, timeout=5, shell=False)
        
        if result.returncode != 0:
            return interface, None
        
        # Parse: "inet 192.168.1.100 netmask 0xffffff00"
        match = re.search(r'inet\s+(\S+)\s+netmask\s+(0x\S+)', result.stdout)
        if not match:
            return interface, None
        
        ip = match.group(1)
        netmask_hex = match.group(2)
        
        # Convert hex netmask to CIDR length
        netmask_int = int(netmask_hex, 16)
        cidr_len = bin(netmask_int).count('1')
        
        # Calculate network address
        ip_parts = [int(x) for x in ip.split('.')]
        network_parts = []
        
        for i in range(4):
            byte_cidr = max(0, min(8, cidr_len - i * 8))
            if byte_cidr == 8:
                network_parts.append(ip_parts[i])
            else:
                mask = (0xFF << (8 - byte_cidr)) & 0xFF
                network_parts.append(ip_parts[i] & mask)
        
        network = '.'.join(map(str, network_parts))
        cidr = f"{network}/{cidr_len}"
        
        return interface, cidr
    
    except Exception as e:
        print(f"Parse BSD config failed: {e}")
        return interface, None


def _parse_interface_config_linux(interface):
    """Parse interface config on Linux using ip addr."""
    try:
        result = subprocess.run(['ip', 'addr', 'show', interface],
                              capture_output=True, text=True, timeout=5, shell=False)
        
        if result.returncode != 0:
            return interface, None
        
        # Parse: "inet 192.168.1.100/24"
        match = re.search(r'inet\s+(\S+/\d+)', result.stdout)
        if match:
            cidr = match.group(1)
            return interface, cidr
    
    except Exception as e:
        print(f"Parse Linux config failed: {e}")
    
    return interface, None
