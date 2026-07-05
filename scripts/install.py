#!/usr/bin/env python3
"""
Installation script for Response Time Calibration

This script handles the installation process including:
- System dependencies
- Python dependencies
- Configuration setup
- Environment validation
"""

import os
import sys
import subprocess
import platform
from pathlib import Path
from typing import Dict, List, Optional

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class Installer:
    """Installation utilities for Response Time Calibration"""
    
    def __init__(self):
        self.project_root = project_root
        self.requirements_file = self.project_root / "requirements.txt"
        self.config_dir = self.project_root / "config"
        
    def check_python_version(self) -> bool:
        """Check if Python version is compatible"""
        print("Checking Python version...")
        
        major, minor = sys.version_info[:2]
        
        if major < 3 or (major == 3 and minor < 8):
            print(f"❌ Python {major}.{minor} is not supported. Requires Python 3.8+")
            return False
        
        print(f"✓ Python {major}.{minor} is compatible")
        return True
    
    def check_system_dependencies(self) -> bool:
        """Check and install system dependencies"""
        print("Checking system dependencies...")
        
        system = platform.system().lower()
        
        if system == "linux":
            return self._install_linux_dependencies()
        elif system == "windows":
            return self._install_windows_dependencies()
        elif system == "darwin":
            return self._install_macos_dependencies()
        else:
            print(f"❌ Unsupported system: {system}")
            return False
    
    def _install_linux_dependencies(self) -> bool:
        """Install Linux dependencies"""
        try:
            # Update package list
            print("Updating package list...")
            subprocess.run(["sudo", "apt-get", "update"], check=True)
            
            # Install dependencies
            print("Installing system dependencies...")
            packages = [
                "ffmpeg",
                "libsndfile1",
                "python3-dev",
                "python3-pip",
                "python3-venv"
            ]
            
            cmd = ["sudo", "apt-get", "install", "-y"] + packages
            subprocess.run(cmd, check=True)
            
            print("✓ Linux dependencies installed")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Error installing Linux dependencies: {e}")
            return False
    
    def _install_windows_dependencies(self) -> bool:
        """Install Windows dependencies"""
        try:
            # Check if Chocolatey is installed
            try:
                subprocess.run(["choco", "--version"], check=True, capture_output=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                print("❌ Chocolatey is not installed. Please install Chocolatey first:")
                print("   https://chocolatey.org/install")
                return False
            
            # Install dependencies
            print("Installing system dependencies...")
            packages = [
                "ffmpeg",
                "python3"
            ]
            
            for package in packages:
                try:
                    subprocess.run(["choco", "install", package, "-y"], check=True)
                except subprocess.CalledProcessError as e:
                    print(f"Warning: Failed to install {package}: {e}")
            
            print("✓ Windows dependencies installed")
            return True
            
        except Exception as e:
            print(f"❌ Error installing Windows dependencies: {e}")
            return False
    
    def _install_macos_dependencies(self) -> bool:
        """Install macOS dependencies"""
        try:
            # Check if Homebrew is installed
            try:
                subprocess.run(["brew", "--version"], check=True, capture_output=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                print("❌ Homebrew is not installed. Please install Homebrew first:")
                print("   /bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"")
                return False
            
            # Install dependencies
            print("Installing system dependencies...")
            packages = [
                "ffmpeg",
                "python3"
            ]
            
            for package in packages:
                try:
                    subprocess.run(["brew", "install", package], check=True)
                except subprocess.CalledProcessError as e:
                    print(f"Warning: Failed to install {package}: {e}")
            
            print("✓ macOS dependencies installed")
            return True
            
        except Exception as e:
            print(f"❌ Error installing macOS dependencies: {e}")
            return False
    
    def install_python_dependencies(self) -> bool:
        """Install Python dependencies"""
        print("Installing Python dependencies...")
        
        try:
            # Upgrade pip
            print("Upgrading pip...")
            subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], check=True)
            
            # Install requirements
            if self.requirements_file.exists():
                print("Installing from requirements.txt...")
                subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(self.requirements_file)], check=True)
            else:
                print("Installing core dependencies...")
                core_deps = [
                    "torch>=2.0.0",
                    "torchaudio>=2.0.0",
                    "librosa>=0.10.0",
                    "numpy>=1.24.0",
                    "pandas>=2.0.0",
                    "pydub>=0.25.0",
                    "scipy>=1.10.0",
                    "scikit-learn>=1.3.0",
                    "funasr>=1.0.0",
                    "silero-vad>=5.0.0",
                    "pyyaml>=6.0",
                    "opencc-python-reimplemented>=0.1.7"
                ]
                
                for dep in core_deps:
                    subprocess.run([sys.executable, "-m", "pip", "install", dep], check=True)
            
            # Install development dependencies
            print("Installing development dependencies...")
            dev_deps = [
                "pytest>=7.0.0",
                "pytest-cov>=4.0.0",
                "black>=23.0.0",
                "flake8>=6.0.0",
                "mypy>=1.0.0",
                "pre-commit>=3.0.0"
            ]
            
            for dep in dev_deps:
                subprocess.run([sys.executable, "-m", "pip", "install", dep], check=True)
            
            print("✓ Python dependencies installed")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Error installing Python dependencies: {e}")
            return False
    
    def setup_configuration(self) -> bool:
        """Setup configuration files"""
        print("Setting up configuration...")
        
        try:
            # Create config directory if it doesn't exist
            self.config_dir.mkdir(exist_ok=True)
            
            # Check if default config exists
            default_config = self.config_dir / "default.yaml"
            if not default_config.exists():
                print("❌ Default configuration file not found")
                return False
            
            print("✓ Configuration setup completed")
            return True
            
        except Exception as e:
            print(f"❌ Error setting up configuration: {e}")
            return False
    
    def validate_installation(self) -> bool:
        """Validate the installation"""
        print("Validating installation...")
        
        try:
            # Check Python imports
            required_modules = [
                "torch",
                "torchaudio",
                "librosa",
                "numpy",
                "pandas",
                "pydub",
                "scipy",
                "sklearn",
                "yaml",
                "funasr",
                "silero_vad"
            ]
            
            missing_modules = []
            
            for module in required_modules:
                try:
                    __import__(module)
                except ImportError:
                    missing_modules.append(module)
            
            if missing_modules:
                print(f"❌ Missing modules: {missing_modules}")
                return False
            
            # Check FFmpeg
            try:
                subprocess.run(["ffmpeg", "-version"], check=True, capture_output=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                print("❌ FFmpeg not found")
                return False
            
            # Check project files
            required_files = [
                "main.py",
                "requirements.txt",
                "README.md",
                "config/default.yaml"
            ]
            
            missing_files = []
            
            for file_path in required_files:
                full_path = self.project_root / file_path
                if not full_path.exists():
                    missing_files.append(file_path)
            
            if missing_files:
                print(f"❌ Missing files: {missing_files}")
                return False
            
            print("✓ Installation validated")
            return True
            
        except Exception as e:
            print(f"❌ Error validating installation: {e}")
            return False
    
    def create_virtual_environment(self, env_name: str = "venv") -> bool:
        """Create a virtual environment"""
        print(f"Creating virtual environment: {env_name}")
        
        try:
            env_path = self.project_root / env_name
            
            if env_path.exists():
                print(f"Virtual environment {env_name} already exists")
                return True
            
            subprocess.run([sys.executable, "-m", "venv", str(env_path)], check=True)
            
            print(f"✓ Virtual environment created: {env_name}")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Error creating virtual environment: {e}")
            return False
    
    def install_pre_commit_hooks(self) -> bool:
        """Install pre-commit hooks"""
        print("Installing pre-commit hooks...")
        
        try:
            # Install pre-commit
            subprocess.run([sys.executable, "-m", "pip", "install", "pre-commit"], check=True)
            
            # Install hooks
            subprocess.run(["pre-commit", "install"], check=True)
            
            print("✓ Pre-commit hooks installed")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Error installing pre-commit hooks: {e}")
            return False
    
    def run_post_install_tests(self) -> bool:
        """Run post-installation tests"""
        print("Running post-installation tests...")
        
        try:
            # Run basic tests
            result = subprocess.run(
                [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print("✓ Post-installation tests passed")
                return True
            else:
                print("❌ Post-installation tests failed")
                print(result.stdout)
                print(result.stderr)
                return False
                
        except Exception as e:
            print(f"❌ Error running post-installation tests: {e}")
            return False
    
    def install(self, create_venv: bool = False, install_dev: bool = False) -> bool:
        """Run the complete installation process"""
        print("Starting installation...")
        
        steps = [
            ("Checking Python version", self.check_python_version),
            ("Installing system dependencies", self.check_system_dependencies),
            ("Installing Python dependencies", self.install_python_dependencies),
            ("Setting up configuration", self.setup_configuration),
            ("Validating installation", self.validate_installation)
        ]
        
        if create_venv:
            steps.insert(2, ("Creating virtual environment", self.create_virtual_environment))
        
        if install_dev:
            steps.append(("Installing pre-commit hooks", self.install_pre_commit_hooks))
            steps.append(("Running post-installation tests", self.run_post_install_tests))
        
        for step_name, step_func in steps:
            print(f"\n{step_name}...")
            if not step_func():
                print(f"❌ {step_name} failed")
                return False
        
        print("\n" + "=" * 60)
        print("✅ Installation completed successfully!")
        print("=" * 60)
        
        if create_venv:
            print(f"\nTo activate the virtual environment:")
            if platform.system().lower() == "windows":
                print(f"  {self.project_root / 'venv' / 'Scripts' / 'activate'}")
            else:
                print(f"  source {self.project_root / 'venv' / 'bin' / 'activate'}")
        
        if install_dev:
            print("\nDevelopment environment is ready!")
            print("Run 'pre-commit run --all-files' to check code quality")
        
        return True


def main():
    """Main function"""
    print("=" * 60)
    print("Response Time Calibration - Installation Script")
    print("=" * 60)
    
    # Parse command line arguments
    import argparse
    
    parser = argparse.ArgumentParser(description='Install Response Time Calibration')
    parser.add_argument('--venv', action='store_true', help='Create virtual environment')
    parser.add_argument('--dev', action='store_true', help='Install development dependencies')
    parser.add_argument('--env-name', type=str, default='venv', help='Virtual environment name')
    
    args = parser.parse_args()
    
    # Create installer
    installer = Installer()
    
    # Run installation
    success = installer.install(
        create_venv=args.venv,
        install_dev=args.dev
    )
    
    if not success:
        print("\n❌ Installation failed")
        sys.exit(1)


if __name__ == "__main__":
    main()