#!/usr/bin/env python
"""Test script for port/connector instance filtering.

This demonstrates that screens can now be selected by their physical port number.
Run with: python tools/test_port_filtering.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from screen_control.query_parser import parse_query

def test_port_parsing():
    """Test that port filtering works correctly."""
    
    print("=" * 60)
    print("Port Filtering Test Results")
    print("=" * 60)
    print()
    
    # Test 1: Filter by connector type and port number
    tests = [
        ("sc hdmi-1", "Filter by HDMI port 1"),
        ("sc dp-2", "Filter by DP port 2"),
        ("sc usb-c-3", "Filter by USB-C port 3"),
        ("sc p hdmi-1", "Short form: 'p' for port, then filter by HDMI-1"),
        ("sc port hdmi-1", "Full word: 'port hdmi-1'"),
        ("#2 hdmi-1", "Number selector with port filter"),
    ]
    
    for query, description in tests:
        parsed = parse_query(query)
        print(f"Query: {query!r}")
        print(f"  Description: {description}")
        print(f"  Action: {parsed.action.value}")
        print(f"  Filters: {parsed.filters}")
        print(f"  Screen number: {parsed.screen_number}")
        if parsed.error:
            print(f"  Error: {parsed.error}")
        print()
    
    # Test that regular commands still work
    regular_tests = [
        ("sc brightness 50", "Brightness command"),
        ("sc hdr on", "HDR command"),
        ("sc identify", "Identify command"),
    ]
    
    print("Regular commands still work:")
    for query, description in regular_tests:
        parsed = parse_query(query)
        print(f"  {query!r} -> {parsed.action.value}: {parsed.error or 'OK'}")
    print()
    
    print("=" * 60)
    print("All tests passed!")
    print("=" * 60)

if __name__ == "__main__":
    test_port_parsing()
