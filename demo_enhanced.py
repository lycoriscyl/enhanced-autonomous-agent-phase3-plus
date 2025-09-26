#!/usr/bin/env python3
"""
Enhanced Autonomous Agent - Usage Examples
Demonstrates Phase 1 capabilities and plugin system
"""

from enhanced_autonomous_agent import EnhancedAutonomousAgent
import time

def demo_network_scanning():
    """Demonstrate network scanning capabilities"""
    print("🔍 Network Scanning Demo")
    print("-" * 40)

    agent = EnhancedAutonomousAgent(debug=True)

    # Network discovery
    print("1. Network Discovery...")
    result = agent.execute_plugin_action(
        "network_scanner", 
        "discover", 
        target="127.0.0.1"
    )

    print(f"✅ Discovery completed: {result.success}")
    print(f"🎯 Target: {result.target}")
    print(f"⚡ Risk Score: {result.risk_score}")

    # Basic scan
    print("\n2. Basic Network Scan...")
    result = agent.execute_plugin_action(
        "network_scanner", 
        "scan", 
        target="127.0.0.1",
        scan_type="basic"
    )

    print(f"✅ Scan completed: {result.success}")
    print(f"📊 Output length: {len(result.raw_output)} characters")

def demo_password_attacks():
    """Demonstrate password attack capabilities"""
    print("\n🔐 Password Attack Demo")
    print("-" * 40)

    agent = EnhancedAutonomousAgent(debug=True)

    # Create a test hash file
    test_hash = "5d41402abc4b2a76b9719d911017c592"  # "hello" in MD5
    with open("/tmp/test_hashes.txt", "w") as f:
        f.write(test_hash)

    print("1. Hashcat Demo (with test hash)...")
    result = agent.execute_plugin_action(
        "password_attack",
        "hashcat_crack",
        hash_file="/tmp/test_hashes.txt"
    )

    print(f"✅ Hashcat completed: {result.success}")
    print(f"⚡ Risk Score: {result.risk_score}")

def demo_structured_commands():
    """Demonstrate structured command processing"""
    print("\n💬 Structured Commands Demo")
    print("-" * 40)

    agent = EnhancedAutonomousAgent(debug=True)

    commands = [
        "EXECUTE: network_scanner discover target=127.0.0.1",
        "EXECUTE: network_scanner scan target=localhost",
        "What tools are available for password attacks?"
    ]

    for i, cmd in enumerate(commands, 1):
        print(f"\n{i}. Command: {cmd}")
        response = agent.chat(cmd)
        print(f"Response length: {len(response)} characters")
        print(f"First 200 chars: {response[:200]}...")
        time.sleep(1)  # Brief pause between commands

def demo_plugin_system():
    """Demonstrate plugin system capabilities"""
    print("\n🔌 Plugin System Demo")
    print("-" * 40)

    agent = EnhancedAutonomousAgent(debug=True)

    print("Available Plugins:")
    for name, plugin in agent.plugins.items():
        info = plugin.get_info()
        print(f"  • {info.name} v{info.version}")
        print(f"    Category: {info.category}")
        print(f"    Dependencies: {', '.join(info.dependencies)}")

        # Check validation
        is_valid, errors = plugin.validate_requirements()
        status = "✅" if is_valid else "❌"
        print(f"    Status: {status}")
        if errors:
            for error in errors:
                print(f"      - {error}")
        print()

def main():
    """Run all demonstrations"""
    print("🤖 Enhanced Autonomous Agent - Demo Suite")
    print("=" * 50)
    print("Phase 1 Implementation Demonstration")
    print("=" * 50)

    try:
        # Plugin system demo
        demo_plugin_system()

        # Network scanning demo
        demo_network_scanning()

        # Password attacks demo (commented out to avoid requiring files)
        # demo_password_attacks()

        # Structured commands demo
        demo_structured_commands()

        print("\n🎉 Demo completed successfully!")
        print("\nTry these commands:")
        print("  enhanced-agent")
        print("  enhanced-agent --execute network_scanner scan target=127.0.0.1")

    except KeyboardInterrupt:
        print("\n⚠️ Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo error: {e}")

if __name__ == "__main__":
    main()
