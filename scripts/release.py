#!/usr/bin/env python3
"""
Release script for Response Time Calibration

This script automates the release process, including:
- Version bumping
- Changelog generation
- Documentation updates
- GitHub release creation
- PyPI publishing
"""

import os
import sys
import re
import subprocess
import datetime
from pathlib import Path
from typing import Optional, Dict, List

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import yaml
from utils.config_loader import ConfigLoader


class ReleaseManager:
    """Release management utilities"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.setup_py = project_root / "setup.py"
        self.pyproject_toml = project_root / "pyproject.toml"
        self.changelog = project_root / "CHANGELOG.md"
        self.config_file = project_root / "config" / "default.yaml"
        
    def get_current_version(self) -> str:
        """Get current version from setup.py or pyproject.toml"""
        try:
            # Try pyproject.toml first
            with open(self.pyproject_toml, 'r', encoding='utf-8') as f:
                content = f.read()
                match = re.search(r'version = ["\']([^"\']+)["\']', content)
                if match:
                    return match.group(1)
        except FileNotFoundError:
            pass
        
        # Fall back to setup.py
        try:
            with open(self.setup_py, 'r', encoding='utf-8') as f:
                content = f.read()
                match = re.search(r'version = ["\']([^"\']+)["\']', content)
                if match:
                    return match.group(1)
        except FileNotFoundError:
            pass
        
        raise ValueError("Could not determine current version")
    
    def bump_version(self, new_version: str, bump_type: str = "patch") -> None:
        """Bump version in setup.py and pyproject.toml"""
        if bump_type == "major":
            version_parts = new_version.split('.')
            if len(version_parts) >= 1:
                version_parts[0] = str(int(version_parts[0]) + 1)
                version_parts[1] = "0"
                version_parts[2] = "0"
        elif bump_type == "minor":
            version_parts = new_version.split('.')
            if len(version_parts) >= 2:
                version_parts[1] = str(int(version_parts[1]) + 1)
                version_parts[2] = "0"
        elif bump_type == "patch":
            version_parts = new_version.split('.')
            if len(version_parts) >= 3:
                version_parts[2] = str(int(version_parts[2]) + 1)
        
        target_version = '.'.join(version_parts[:3])
        
        # Update pyproject.toml
        try:
            with open(self.pyproject_toml, 'r', encoding='utf-8') as f:
                content = f.read()
            
            content = re.sub(
                r'version = ["\'][^"\']+["\']',
                f'version = "{target_version}"',
                content
            )
            
            with open(self.pyproject_toml, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"✓ Updated version in pyproject.toml to {target_version}")
        except FileNotFoundError:
            pass
        
        # Update setup.py
        try:
            with open(self.setup_py, 'r', encoding='utf-8') as f:
                content = f.read()
            
            content = re.sub(
                r'version = ["\'][^"\']+["\']',
                f'version = "{target_version}"',
                content
            )
            
            with open(self.setup_py, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"✓ Updated version in setup.py to {target_version}")
        except FileNotFoundError:
            pass
    
    def update_changelog(self, version: str, date: str, changes: Dict[str, List[str]]) -> None:
        """Update CHANGELOG.md with new version"""
        with open(self.changelog, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Create new changelog entry
        changelog_entry = f"\n## [{version}] - {date}\n\n"
        
        for section, items in changes.items():
            if items:
                changelog_entry += f"### {section.title()}\n\n"
                for item in items:
                    changelog_entry += f"- {item}\n"
                changelog_entry += "\n"
        
        # Insert before the first version entry
        version_pattern = r'## \[Unreleased\]|## \[\d+\.\d+\.\d+\]'
        match = re.search(version_pattern, content)
        
        if match:
            insert_pos = match.start()
            new_content = content[:insert_pos] + changelog_entry + content[insert_pos:]
        else:
            new_content = content + changelog_entry
        
        with open(self.changelog, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print(f"✓ Updated CHANGELOG.md for version {version}")
    
    def run_tests(self) -> bool:
        """Run test suite"""
        print("🧪 Running test suite...")
        
        try:
            # Run unit tests
            result = subprocess.run(
                [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print("✓ All tests passed")
                return True
            else:
                print("❌ Tests failed:")
                print(result.stdout)
                print(result.stderr)
                return False
                
        except Exception as e:
            print(f"❌ Error running tests: {e}")
            return False
    
    def build_package(self) -> bool:
        """Build distribution packages"""
        print("📦 Building package...")
        
        try:
            # Clean previous builds
            subprocess.run(
                [sys.executable, "-c", "import shutil; shutil.rmtree('dist', ignore_errors=True)"],
                cwd=self.project_root,
                capture_output=True
            )
            
            # Build package
            result = subprocess.run(
                [sys.executable, "-m", "build"],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print("✓ Package built successfully")
                return True
            else:
                print("❌ Build failed:")
                print(result.stdout)
                print(result.stderr)
                return False
                
        except Exception as e:
            print(f"❌ Error building package: {e}")
            return False
    
    def check_package(self) -> bool:
        """Check built package"""
        print("🔍 Checking package...")
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "twine", "check", "dist/*"],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print("✓ Package check passed")
                return True
            else:
                print("❌ Package check failed:")
                print(result.stdout)
                print(result.stderr)
                return False
                
        except Exception as e:
            print(f"❌ Error checking package: {e}")
            return False
    
    def create_git_tag(self, version: str) -> bool:
        """Create git tag"""
        print(f"🏷️ Creating git tag v{version}...")
        
        try:
            # Add changed files
            subprocess.run(
                ["git", "add", "setup.py", "pyproject.toml", "CHANGELOG.md"],
                cwd=self.project_root,
                check=True
            )
            
            # Commit changes
            subprocess.run(
                ["git", "commit", "-m", f"Bump version to {version}"],
                cwd=self.project_root,
                check=True
            )
            
            # Create tag
            subprocess.run(
                ["git", "tag", "-a", f"v{version}", "-m", f"Release version {version}"],
                cwd=self.project_root,
                check=True
            )
            
            print(f"✓ Git tag v{version} created")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Error creating git tag: {e}")
            return False
    
    def push_to_git(self) -> bool:
        """Push changes to git"""
        print("📤 Pushing to git...")
        
        try:
            # Push changes
            subprocess.run(
                ["git", "push", "origin", "main"],
                cwd=self.project_root,
                check=True
            )
            
            # Push tags
            subprocess.run(
                ["git", "push", "--tags", "origin"],
                cwd=self.project_root,
                check=True
            )
            
            print("✓ Changes pushed to git")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Error pushing to git: {e}")
            return False
    
    def create_github_release(self, version: str) -> bool:
        """Create GitHub release"""
        print(f"🚀 Creating GitHub release v{version}...")
        
        try:
            # Use GitHub CLI if available
            result = subprocess.run(
                ["gh", "release", "create", f"v{version}", 
                 f"CHANGELOG.md", 
                 "--title", f"Release v{version}",
                 "--notes-file", "RELEASE_NOTES.md"],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print(f"✓ GitHub release v{version} created")
                return True
            else:
                print("❌ GitHub release creation failed:")
                print(result.stdout)
                print(result.stderr)
                return False
                
        except FileNotFoundError:
            print("⚠️ GitHub CLI not available, skipping release creation")
            return True
        except Exception as e:
            print(f"❌ Error creating GitHub release: {e}")
            return False


def main():
    """Main release process"""
    print("=" * 60)
    print("Response Time Calibration - Release Process")
    print("=" * 60)
    
    # Initialize release manager
    release_manager = ReleaseManager(project_root)
    
    # Get current version
    current_version = release_manager.get_current_version()
    print(f"Current version: {current_version}")
    
    # Parse new version
    version_parts = current_version.split('.')
    if len(version_parts) < 3:
        print("❌ Invalid version format")
        sys.exit(1)
    
    # Determine bump type
    bump_type = input("Bump type (major/minor/patch): ").lower().strip()
    if bump_type not in ["major", "minor", "patch"]:
        print("❌ Invalid bump type")
        sys.exit(1)
    
    # Calculate new version
    if bump_type == "major":
        new_version = f"{int(version_parts[0]) + 1}.0.0"
    elif bump_type == "minor":
        new_version = f"{version_parts[0]}.{int(version_parts[1]) + 1}.0"
    else:  # patch
        new_version = f"{version_parts[0]}.{version_parts[1]}.{int(version_parts[2]) + 1}"
    
    print(f"New version: {new_version}")
    
    # Get changes for changelog
    print("\nPlease provide changes for this release:")
    print("Format: section: description")
    print("Sections: Added, Changed, Deprecated, Removed, Fixed, Security")
    print("Empty line to finish")
    
    changes = {
        "Added": [],
        "Changed": [],
        "Deprecated": [],
        "Removed": [],
        "Fixed": [],
        "Security": []
    }
    
    while True:
        try:
            line = input("> ").strip()
            if not line:
                break
            
            if ":" in line:
                section, description = line.split(":", 1)
                section = section.strip()
                description = description.strip()
                
                if section in changes:
                    changes[section].append(description)
                else:
                    print(f"❌ Unknown section: {section}")
            else:
                print("❌ Invalid format. Use: section: description")
                
        except EOFError:
            break
    
    # Confirm release
    print(f"\nRelease Summary:")
    print(f"Version: {new_version}")
    print(f"Bump type: {bump_type}")
    print(f"Date: {datetime.datetime.now().strftime('%Y-%m-%d')}")
    print(f"Changes:")
    for section, items in changes.items():
        if items:
            print(f"  {section}:")
            for item in items:
                print(f"    - {item}")
    
    confirm = input("\nProceed with release? (y/N): ").lower().strip()
    if confirm != 'y':
        print("❌ Release cancelled")
        sys.exit(0)
    
    # Run release process
    success = True
    
    # Step 1: Run tests
    if not release_manager.run_tests():
        print("❌ Tests failed. Aborting release.")
        sys.exit(1)
    
    # Step 2: Bump version
    release_manager.bump_version(new_version, bump_type)
    
    # Step 3: Update changelog
    release_manager.update_changelog(new_version, datetime.datetime.now().strftime('%Y-%m-%d'), changes)
    
    # Step 4: Build package
    if not release_manager.build_package():
        print("❌ Build failed. Aborting release.")
        sys.exit(1)
    
    # Step 5: Check package
    if not release_manager.check_package():
        print("❌ Package check failed. Aborting release.")
        sys.exit(1)
    
    # Step 6: Create git tag
    if not release_manager.create_git_tag(new_version):
        print("❌ Failed to create git tag. Aborting release.")
        sys.exit(1)
    
    # Step 7: Push to git
    if not release_manager.push_to_git():
        print("❌ Failed to push to git. Aborting release.")
        sys.exit(1)
    
    # Step 8: Create GitHub release
    if not release_manager.create_github_release(new_version):
        print("❌ Failed to create GitHub release")
        success = False
    
    # Final result
    print("\n" + "=" * 60)
    if success:
        print("✅ Release completed successfully!")
        print(f"Version {new_version} has been released!")
        print("=" * 60)
    else:
        print("❌ Release completed with errors")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()