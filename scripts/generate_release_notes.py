#!/usr/bin/env python3
"""
Release notes generator for Response Time Calibration

This script generates release notes from GitHub issues and pull requests.
"""

import os
import sys
import json
import requests
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class ReleaseNotesGenerator:
    """Generate release notes from GitHub data"""
    
    def __init__(self, repo: str = "yourusername/Response-Time-Calibration", 
                 token: Optional[str] = None):
        self.repo = repo
        self.token = token or os.getenv("GITHUB_TOKEN")
        self.api_base = "https://api.github.com"
        
    def make_request(self, endpoint: str) -> Dict:
        """Make authenticated request to GitHub API"""
        headers = {}
        if self.token:
            headers["Authorization"] = f"token {self.token}"
        
        response = requests.get(f"{self.api_base}/repos/{self.repo}/{endpoint}", headers=headers)
        response.raise_for_status()
        return response.json()
    
    def get_issues(self, milestone: str, state: str = "closed") -> List[Dict]:
        """Get issues for a specific milestone"""
        params = {
            "milestone": milestone,
            "state": state,
            "sort": "created",
            "direction": "asc"
        }
        
        response = requests.get(
            f"{self.api_base}/repos/{self.repo}/issues",
            params=params,
            headers={"Authorization": f"token {self.token}"} if self.token else {}
        )
        response.raise_for_status()
        
        issues = []
        for issue in response.json():
            if "pull_request" not in issue:
                issues.append(issue)
        
        return issues
    
    def get_pull_requests(self, milestone: str, state: str = "closed") -> List[Dict]:
        """Get pull requests for a specific milestone"""
        params = {
            "milestone": milestone,
            "state": state,
            "sort": "created",
            "direction": "asc"
        }
        
        response = requests.get(
            f"{self.api_base}/repos/{self.repo}/pulls",
            params=params,
            headers={"Authorization": f"token {self.token}"} if self.token else {}
        )
        response.raise_for_status()
        
        return response.json()
    
    def get_milestones(self, state: str = "all") -> List[Dict]:
        """Get all milestones"""
        response = requests.get(
            f"{self.api_base}/repos/{self.repo}/milestones",
            params={"state": state, "sort": "due_on", "direction": "asc"},
            headers={"Authorization": f"token {self.token}"} if self.token else {}
        )
        response.raise_for_status()
        
        return response.json()
    
    def categorize_issues(self, issues: List[Dict]) -> Dict[str, List[Dict]]:
        """Categorize issues by labels"""
        categories = {
            "Features": [],
            "Bug Fixes": [],
            "Documentation": [],
            "Performance": [],
            "Dependencies": [],
            "Tests": [],
            "Security": [],
            "Other": []
        }
        
        for issue in issues:
            labels = [label["name"].lower() for label in issue.get("labels", [])]
            
            if any("feature" in label or "enhancement" in label for label in labels):
                categories["Features"].append(issue)
            elif any("bug" in label or "fix" in label or "error" in label for label in labels):
                categories["Bug Fixes"].append(issue)
            elif any("documentation" in label or "docs" in label for label in labels):
                categories["Documentation"].append(issue)
            elif any("performance" in label or "perf" in label for label in labels):
                categories["Performance"].append(issue)
            elif any("dependency" in label or "deps" in label for label in labels):
                categories["Dependencies"].append(issue)
            elif any("test" in label or "testing" in label for label in labels):
                categories["Tests"].append(issue)
            elif any("security" in label for label in labels):
                categories["Security"].append(issue)
            else:
                categories["Other"].append(issue)
        
        return categories
    
    def categorize_pull_requests(self, prs: List[Dict]) -> Dict[str, List[Dict]]:
        """Categorize pull requests by labels"""
        categories = {
            "Features": [],
            "Bug Fixes": [],
            "Documentation": [],
            "Performance": [],
            "Dependencies": [],
            "Tests": [],
            "Code Quality": [],
            "Other": []
        }
        
        for pr in prs:
            labels = [label["name"].lower() for label in pr.get("labels", [])]
            
            if any("feature" in label or "enhancement" in label for label in labels):
                categories["Features"].append(pr)
            elif any("bug" in label or "fix" in label or "error" in label for label in labels):
                categories["Bug Fixes"].append(pr)
            elif any("documentation" in label or "docs" in label for label in labels):
                categories["Documentation"].append(pr)
            elif any("performance" in label or "perf" in label for label in labels):
                categories["Performance"].append(pr)
            elif any("dependency" in label or "deps" in label for label in labels):
                categories["Dependencies"].append(pr)
            elif any("test" in label or "testing" in label for label in labels):
                categories["Tests"].append(pr)
            elif any("quality" in label or "refactor" in label or "style" in label for label in labels):
                categories["Code Quality"].append(pr)
            else:
                categories["Other"].append(pr)
        
        return categories
    
    def format_issue(self, issue: Dict) -> str:
        """Format a single issue for release notes"""
        title = issue["title"]
        number = issue["number"]
        html_url = issue["html_url"]
        
        return f"- {title} (#{number}) [{html_url}]"
    
    def format_pull_request(self, pr: Dict) -> str:
        """Format a single pull request for release notes"""
        title = pr["title"]
        number = pr["number"]
        html_url = pr["html_url"]
        user = pr["user"]["login"]
        
        return f"- {title} by @{user} (#{number}) [{html_url}]"
    
    def generate_release_notes(self, version: str, milestone: str) -> str:
        """Generate release notes for a version"""
        print(f"Generating release notes for version {version}...")
        
        # Get issues and pull requests
        issues = self.get_issues(milestone)
        prs = self.get_pull_requests(milestone)
        
        # Categorize them
        issue_categories = self.categorize_issues(issues)
        pr_categories = self.categorize_pull_requests(prs)
        
        # Generate release notes
        release_notes = f"# Release Notes - {version}\n\n"
        release_notes += f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        # Summary
        total_issues = len(issues)
        total_prs = len(prs)
        release_notes += f"## Summary\n"
        release_notes += f"- **Total Issues Closed**: {total_issues}\n"
        release_notes += f"- **Total Pull Requests Merged**: {total_prs}\n\n"
        
        # Pull Requests
        if total_prs > 0:
            release_notes += "## Pull Requests\n\n"
            
            for category, pr_list in pr_categories.items():
                if pr_list:
                    release_notes += f"### {category}\n"
                    for pr in pr_list:
                        release_notes += self.format_pull_request(pr) + "\n"
                    release_notes += "\n"
        
        # Issues
        if total_issues > 0:
            release_notes += "## Issues\n\n"
            
            for category, issue_list in issue_categories.items():
                if issue_list:
                    release_notes += f"### {category}\n"
                    for issue in issue_list:
                        release_notes += self.format_issue(issue) + "\n"
                    release_notes += "\n"
        
        # Contributors
        all_users = set()
        for pr in prs:
            all_users.add(pr["user"]["login"])
        
        if all_users:
            release_notes += "## Contributors\n\n"
            release_notes += "Thank you to everyone who contributed to this release:\n"
            for user in sorted(all_users):
                release_notes += f"- @{user}\n"
            release_notes += "\n"
        
        return release_notes
    
    def get_latest_milestone(self) -> Optional[str]:
        """Get the latest milestone"""
        milestones = self.get_milestones()
        
        if not milestones:
            return None
        
        # Return the most recent milestone
        return milestones[-1]["title"]
    
    def create_release_notes_file(self, version: str, milestone: str, output_path: Path):
        """Create release notes file"""
        try:
            release_notes = self.generate_release_notes(version, milestone)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(release_notes)
            
            print(f"✓ Release notes saved to: {output_path}")
            return True
            
        except Exception as e:
            print(f"❌ Error generating release notes: {e}")
            return False


def main():
    """Main function"""
    print("=" * 60)
    print("Response Time Calibration - Release Notes Generator")
    print("=" * 60)
    
    # Parse command line arguments
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate release notes from GitHub data')
    parser.add_argument('--repo', type=str, default='yourusername/Response-Time-Calibration',
                       help='GitHub repository name')
    parser.add_argument('--token', type=str, help='GitHub personal access token')
    parser.add_argument('--version', type=str, help='Version number')
    parser.add_argument('--milestone', type=str, help='Milestone name')
    parser.add_argument('--output', type=str, default='RELEASE_NOTES.md',
                       help='Output file path')
    
    args = parser.parse_args()
    
    # Create release notes generator
    generator = ReleaseNotesGenerator(args.repo, args.token)
    
    # Get version and milestone
    version = args.version
    milestone = args.milestone
    
    if not version:
        print("❌ Version is required")
        sys.exit(1)
    
    if not milestone:
        # Try to get latest milestone
        milestone = generator.get_latest_milestone()
        if not milestone:
            print("❌ Could not determine milestone")
            sys.exit(1)
        print(f"Using milestone: {milestone}")
    
    # Generate release notes
    output_path = Path(args.output)
    success = generator.create_release_notes_file(version, milestone, output_path)
    
    if success:
        print("\n✅ Release notes generated successfully!")
    else:
        print("\n❌ Failed to generate release notes")
        sys.exit(1)


if __name__ == "__main__":
    main()