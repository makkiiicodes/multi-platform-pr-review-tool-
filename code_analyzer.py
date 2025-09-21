"""
Comprehensive Code Quality Analyzer and Scoring System

This module provides detailed code analysis including structure, readability,
bug detection, performance, and security analysis with scoring capabilities.
"""

import re
import ast
import logging
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import statistics

logger = logging.getLogger(__name__)


class SeverityLevel(Enum):
    """Severity levels for code issues."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class CodeIssue:
    """Represents a code quality issue."""
    line_number: int
    issue_type: str
    severity: SeverityLevel
    message: str
    suggestion: str
    file_path: str = ""
    code_snippet: str = ""


@dataclass
class QualityScore:
    """Comprehensive quality score for code analysis."""
    overall_score: float  # 0-100
    structure_score: float
    readability_score: float
    security_score: float
    performance_score: float
    maintainability_score: float
    issues_count: int
    critical_issues: int
    high_issues: int
    medium_issues: int
    low_issues: int


class CodeAnalyzer:
    """Comprehensive code quality analyzer."""
    
    def __init__(self):
        self.issues: List[CodeIssue] = []
        self.file_stats: Dict[str, Dict] = {}
    
    def analyze_diff(self, diff_content: str, files_changed: List[str]) -> Tuple[List[CodeIssue], QualityScore]:
        """
        Analyze diff content for code quality issues.
        
        Args:
            diff_content: Raw diff content
            files_changed: List of changed files
            
        Returns:
            Tuple of (issues list, quality score)
        """
        self.issues = []
        self.file_stats = {}
        
        # Parse diff content
        self._parse_diff(diff_content, files_changed)
        
        # Perform various analyses
        self._analyze_structure()
        self._analyze_readability()
        self._analyze_security()
        self._analyze_performance()
        self._analyze_maintainability()
        
        # Calculate quality score
        quality_score = self._calculate_quality_score()
        
        return self.issues, quality_score
    
    def _parse_diff(self, diff_content: str, files_changed: List[str]):
        """Parse diff content and extract code changes."""
        current_file = None
        current_line = 0
        added_lines = []
        
        for line in diff_content.split('\n'):
            if line.startswith('diff --git'):
                # New file section
                parts = line.split()
                if len(parts) >= 4:
                    current_file = parts[3].replace('b/', '')
                    current_line = 0
                    added_lines = []
            elif line.startswith('@@'):
                # Line number information
                match = re.search(r'@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@', line)
                if match:
                    current_line = int(match.group(1))
            elif line.startswith('+') and not line.startswith('+++'):
                # Added line
                code_line = line[1:]
                added_lines.append((current_line, code_line))
                current_line += 1
            elif line.startswith('-') and not line.startswith('---'):
                # Removed line (skip for now)
                pass
        
        # Store file information
        for file_path in files_changed:
            self.file_stats[file_path] = {
                'added_lines': [line for line_num, line in added_lines],
                'total_lines': len([line for line_num, line in added_lines]),
                'file_type': self._get_file_type(file_path)
            }
    
    def _get_file_type(self, file_path: str) -> str:
        """Determine file type from extension."""
        if file_path.endswith('.py'):
            return 'python'
        elif file_path.endswith(('.js', '.ts', '.jsx', '.tsx')):
            return 'javascript'
        elif file_path.endswith(('.java', '.kt')):
            return 'java'
        elif file_path.endswith(('.go')):
            return 'go'
        elif file_path.endswith(('.rs')):
            return 'rust'
        elif file_path.endswith(('.cpp', '.c', '.h', '.hpp')):
            return 'cpp'
        elif file_path.endswith(('.cs')):
            return 'csharp'
        else:
            return 'unknown'
    
    def _analyze_structure(self):
        """Analyze code structure and organization."""
        for file_path, stats in self.file_stats.items():
            if stats['file_type'] == 'python':
                self._analyze_python_structure(file_path, stats)
            elif stats['file_type'] == 'javascript':
                self._analyze_javascript_structure(file_path, stats)
    
    def _analyze_python_structure(self, file_path: str, stats: Dict):
        """Analyze Python code structure."""
        for line_num, line in enumerate(stats['added_lines'], 1):
            # Check for proper imports
            if line.strip().startswith('import ') or line.strip().startswith('from '):
                if ',' in line and 'import' in line:
                    self.issues.append(CodeIssue(
                        line_number=line_num,
                        issue_type="structure",
                        severity=SeverityLevel.MEDIUM,
                        message="Multiple imports on single line",
                        suggestion="Split imports into separate lines for better readability",
                        file_path=file_path,
                        code_snippet=line.strip()
                    ))
            
            # Check for long lines
            if len(line) > 120:
                self.issues.append(CodeIssue(
                    line_number=line_num,
                    issue_type="structure",
                    severity=SeverityLevel.LOW,
                    message="Line too long (>120 characters)",
                    suggestion="Break long lines for better readability",
                    file_path=file_path,
                    code_snippet=line.strip()
                ))
            
            # Check for proper function/class definitions
            if re.match(r'^\s*(def|class)\s+[a-z]', line):
                self.issues.append(CodeIssue(
                    line_number=line_num,
                    issue_type="structure",
                    severity=SeverityLevel.MEDIUM,
                    message="Function/class name should use snake_case",
                    suggestion="Use snake_case for function names and PascalCase for class names",
                    file_path=file_path,
                    code_snippet=line.strip()
                ))
    
    def _analyze_javascript_structure(self, file_path: str, stats: Dict):
        """Analyze JavaScript/TypeScript code structure."""
        for line_num, line in enumerate(stats['added_lines'], 1):
            # Check for semicolons
            if line.strip() and not line.strip().endswith((';', '{', '}', ':', ',')):
                if not re.match(r'^\s*(if|for|while|switch|function|class|const|let|var)', line.strip()):
                    self.issues.append(CodeIssue(
                        line_number=line_num,
                        issue_type="structure",
                        severity=SeverityLevel.LOW,
                        message="Missing semicolon",
                        suggestion="Add semicolon at end of statement",
                        file_path=file_path,
                        code_snippet=line.strip()
                    ))
            
            # Check for var usage
            if re.match(r'^\s*var\s+', line):
                self.issues.append(CodeIssue(
                    line_number=line_num,
                    issue_type="structure",
                    severity=SeverityLevel.MEDIUM,
                    message="Use 'let' or 'const' instead of 'var'",
                    suggestion="Replace 'var' with 'let' or 'const' for better scoping",
                    file_path=file_path,
                    code_snippet=line.strip()
                ))
    
    def _analyze_readability(self):
        """Analyze code readability."""
        for file_path, stats in self.file_stats.items():
            # Check for magic numbers
            for line_num, line in enumerate(stats['added_lines'], 1):
                magic_numbers = re.findall(r'\b\d{2,}\b', line)
                for magic_num in magic_numbers:
                    if magic_num not in ['0', '1', '10', '100', '1000']:  # Common exceptions
                        self.issues.append(CodeIssue(
                            line_number=line_num,
                            issue_type="readability",
                            severity=SeverityLevel.MEDIUM,
                            message=f"Magic number detected: {magic_num}",
                            suggestion="Define as named constant with descriptive name",
                            file_path=file_path,
                            code_snippet=line.strip()
                        ))
            
            # Check for hardcoded strings
            for line_num, line in enumerate(stats['added_lines'], 1):
                if re.search(r'"[^"]{20,}"', line) or re.search(r"'[^']{20,}'", line):
                    self.issues.append(CodeIssue(
                        line_number=line_num,
                        issue_type="readability",
                        severity=SeverityLevel.LOW,
                        message="Long hardcoded string detected",
                        suggestion="Consider extracting to constants or configuration",
                        file_path=file_path,
                        code_snippet=line.strip()
                    ))
    
    def _analyze_security(self):
        """Analyze code for security issues."""
        security_patterns = {
            'sql_injection': [
                (r'execute\s*\(\s*["\'].*%s.*["\']', 'Potential SQL injection vulnerability'),
                (r'query\s*\(\s*["\'].*\+.*["\']', 'String concatenation in SQL query'),
            ],
            'xss': [
                (r'innerHTML\s*=', 'Potential XSS vulnerability with innerHTML'),
                (r'document\.write\s*\(', 'Potential XSS vulnerability with document.write'),
            ],
            'path_traversal': [
                (r'open\s*\(\s*["\'][^"\']*\.\./', 'Potential path traversal vulnerability'),
                (r'file_get_contents\s*\(\s*["\'][^"\']*\.\./', 'Potential path traversal vulnerability'),
            ],
            'hardcoded_secrets': [
                (r'password\s*=\s*["\'][^"\']+["\']', 'Hardcoded password detected'),
                (r'api_key\s*=\s*["\'][^"\']+["\']', 'Hardcoded API key detected'),
                (r'secret\s*=\s*["\'][^"\']+["\']', 'Hardcoded secret detected'),
            ]
        }
        
        for file_path, stats in self.file_stats.items():
            for line_num, line in enumerate(stats['added_lines'], 1):
                for category, patterns in security_patterns.items():
                    for pattern, message in patterns:
                        if re.search(pattern, line, re.IGNORECASE):
                            self.issues.append(CodeIssue(
                                line_number=line_num,
                                issue_type="security",
                                severity=SeverityLevel.HIGH,
                                message=message,
                                suggestion=f"Review {category} vulnerability and implement proper safeguards",
                                file_path=file_path,
                                code_snippet=line.strip()
                            ))
    
    def _analyze_performance(self):
        """Analyze code for performance issues."""
        performance_patterns = {
            'nested_loops': [
                (r'for\s+.*:\s*\n.*for\s+.*:', 'Nested loops detected'),
            ],
            'inefficient_string': [
                (r'str\s*\+\s*str\s*\+\s*str', 'String concatenation in loop'),
                (r'\.join\s*\(\s*\[\s*str\s*\(', 'Inefficient string joining'),
            ],
            'memory_leaks': [
                (r'global\s+\w+', 'Global variable usage'),
                (r'\.append\s*\(\s*\[\s*\]', 'Potential memory leak with nested lists'),
            ]
        }
        
        for file_path, stats in self.file_stats.items():
            for line_num, line in enumerate(stats['added_lines'], 1):
                for category, patterns in performance_patterns.items():
                    for pattern, message in patterns:
                        if re.search(pattern, line, re.IGNORECASE):
                            self.issues.append(CodeIssue(
                                line_number=line_num,
                                issue_type="performance",
                                severity=SeverityLevel.MEDIUM,
                                message=message,
                                suggestion=f"Consider optimizing {category} for better performance",
                                file_path=file_path,
                                code_snippet=line.strip()
                            ))
    
    def _analyze_maintainability(self):
        """Analyze code maintainability."""
        for file_path, stats in self.file_stats.items():
            # Check for complex functions
            function_lines = 0
            for line_num, line in enumerate(stats['added_lines'], 1):
                if re.match(r'^\s*def\s+', line):
                    function_lines = 1
                elif re.match(r'^\s*class\s+', line):
                    function_lines = 1
                elif re.match(r'^\s*[a-zA-Z_][a-zA-Z0-9_]*\s*\(', line):
                    function_lines += 1
                    if function_lines > 50:
                        self.issues.append(CodeIssue(
                            line_number=line_num,
                            issue_type="maintainability",
                            severity=SeverityLevel.MEDIUM,
                            message="Function/class too long (>50 lines)",
                            suggestion="Consider breaking into smaller functions",
                            file_path=file_path,
                            code_snippet=line.strip()
                        ))
            
            # Check for TODO/FIXME comments
            for line_num, line in enumerate(stats['added_lines'], 1):
                if re.search(r'(TODO|FIXME|HACK|XXX)', line, re.IGNORECASE):
                    self.issues.append(CodeIssue(
                        line_number=line_num,
                        issue_type="maintainability",
                        severity=SeverityLevel.LOW,
                        message="TODO/FIXME comment detected",
                        suggestion="Address the TODO/FIXME before merging",
                        file_path=file_path,
                        code_snippet=line.strip()
                    ))
    
    def _calculate_quality_score(self) -> QualityScore:
        """Calculate comprehensive quality score."""
        if not self.issues:
            return QualityScore(
                overall_score=100.0,
                structure_score=100.0,
                readability_score=100.0,
                security_score=100.0,
                performance_score=100.0,
                maintainability_score=100.0,
                issues_count=0,
                critical_issues=0,
                high_issues=0,
                medium_issues=0,
                low_issues=0
            )
        
        # Count issues by severity
        critical_issues = len([i for i in self.issues if i.severity == SeverityLevel.CRITICAL])
        high_issues = len([i for i in self.issues if i.severity == SeverityLevel.HIGH])
        medium_issues = len([i for i in self.issues if i.severity == SeverityLevel.MEDIUM])
        low_issues = len([i for i in self.issues if i.severity == SeverityLevel.LOW])
        
        # Calculate scores by category
        structure_issues = [i for i in self.issues if i.issue_type == "structure"]
        readability_issues = [i for i in self.issues if i.issue_type == "readability"]
        security_issues = [i for i in self.issues if i.issue_type == "security"]
        performance_issues = [i for i in self.issues if i.issue_type == "performance"]
        maintainability_issues = [i for i in self.issues if i.issue_type == "maintainability"]
        
        # Calculate weighted scores
        structure_score = max(0, 100 - len(structure_issues) * 5)
        readability_score = max(0, 100 - len(readability_issues) * 3)
        security_score = max(0, 100 - len(security_issues) * 15)
        performance_score = max(0, 100 - len(performance_issues) * 8)
        maintainability_score = max(0, 100 - len(maintainability_issues) * 4)
        
        # Calculate overall score with weights
        overall_score = (
            structure_score * 0.2 +
            readability_score * 0.2 +
            security_score * 0.3 +
            performance_score * 0.15 +
            maintainability_score * 0.15
        )
        
        return QualityScore(
            overall_score=round(overall_score, 1),
            structure_score=round(structure_score, 1),
            readability_score=round(readability_score, 1),
            security_score=round(security_score, 1),
            performance_score=round(performance_score, 1),
            maintainability_score=round(maintainability_score, 1),
            issues_count=len(self.issues),
            critical_issues=critical_issues,
            high_issues=high_issues,
            medium_issues=medium_issues,
            low_issues=low_issues
        )


def generate_inline_comments(issues: List[CodeIssue]) -> List[Dict[str, Any]]:
    """Generate inline review comments for git platforms."""
    comments = []
    
    for issue in issues:
        comment = {
            "path": issue.file_path,
            "line": issue.line_number,
            "body": f"**{issue.severity.value.upper()}**: {issue.message}\n\n**Suggestion**: {issue.suggestion}",
            "side": "RIGHT",  # For added lines
            "start_line": issue.line_number,
            "start_side": "RIGHT"
        }
        comments.append(comment)
    
    return comments
