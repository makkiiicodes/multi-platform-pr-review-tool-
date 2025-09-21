"""
CI/CD Integration Module for Multi-Platform PR Review Tool

This module provides integration capabilities with popular CI/CD platforms
for automated PR/MR reviews and quality gates.
"""

import os
import json
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import requests
from backend import review_pr_multi_platform
from git_adapters import GitServerType

logger = logging.getLogger(__name__)


class CICDPlatform(Enum):
    """Supported CI/CD platforms."""
    GITHUB_ACTIONS = "github_actions"
    GITLAB_CI = "gitlab_ci"
    JENKINS = "jenkins"
    AZURE_DEVOPS = "azure_devops"
    CIRCLE_CI = "circle_ci"
    TRAVIS_CI = "travis_ci"


@dataclass
class QualityGate:
    """Quality gate configuration."""
    min_overall_score: float = 70.0
    max_critical_issues: int = 0
    max_high_issues: int = 2
    max_medium_issues: int = 10
    max_low_issues: int = 50
    require_security_review: bool = True
    min_security_score: float = 80.0


@dataclass
class CICDResult:
    """CI/CD integration result."""
    success: bool
    quality_score: float
    issues_count: int
    critical_issues: int
    high_issues: int
    message: str
    details: Dict[str, Any]


class CICDIntegrator:
    """CI/CD integration handler."""
    
    def __init__(self, platform: CICDPlatform, quality_gate: Optional[QualityGate] = None):
        self.platform = platform
        self.quality_gate = quality_gate or QualityGate()
        self.logger = logging.getLogger(f"{__name__}.{platform.value}")
    
    def run_quality_check(self, server_type: str, owner: str, repo: str, pr_number: int) -> CICDResult:
        """
        Run quality check for CI/CD pipeline.
        
        Args:
            server_type: Git server type
            owner: Repository owner
            repo: Repository name
            pr_number: PR/MR number
            
        Returns:
            CICDResult with quality check results
        """
        try:
            self.logger.info(f"Running quality check for {server_type}/{owner}/{repo}#{pr_number}")
            
            # Perform comprehensive PR review
            review_result = review_pr_multi_platform(
                server_type=server_type,
                owner=owner,
                repo=repo,
                pr_number=pr_number
            )
            
            # Extract quality metrics
            quality_score = review_result.get('quality_score', {})
            issues_summary = review_result.get('issues_summary', {})
            
            overall_score = quality_score.get('overall', 0)
            critical_issues = issues_summary.get('critical', 0)
            high_issues = issues_summary.get('high', 0)
            medium_issues = issues_summary.get('medium', 0)
            low_issues = issues_summary.get('low', 0)
            total_issues = issues_summary.get('total', 0)
            
            # Check quality gate
            gate_passed, failure_reasons = self._check_quality_gate(
                overall_score, critical_issues, high_issues, 
                medium_issues, low_issues, quality_score.get('security', 0)
            )
            
            # Generate result
            result = CICDResult(
                success=gate_passed,
                quality_score=overall_score,
                issues_count=total_issues,
                critical_issues=critical_issues,
                high_issues=high_issues,
                message=self._generate_result_message(gate_passed, failure_reasons),
                details={
                    'quality_scores': quality_score,
                    'issues_summary': issues_summary,
                    'failure_reasons': failure_reasons,
                    'review_url': review_result.get('url', ''),
                    'server_type': server_type
                }
            )
            
            self.logger.info(f"Quality check completed: {'PASSED' if gate_passed else 'FAILED'} (Score: {overall_score})")
            return result
            
        except Exception as e:
            self.logger.error(f"Quality check failed: {e}")
            return CICDResult(
                success=False,
                quality_score=0,
                issues_count=0,
                critical_issues=0,
                high_issues=0,
                message=f"Quality check failed: {str(e)}",
                details={'error': str(e)}
            )
    
    def _check_quality_gate(self, overall_score: float, critical_issues: int, 
                           high_issues: int, medium_issues: int, low_issues: int, 
                           security_score: float) -> tuple[bool, List[str]]:
        """Check if PR meets quality gate requirements."""
        failure_reasons = []
        
        if overall_score < self.quality_gate.min_overall_score:
            failure_reasons.append(f"Overall score {overall_score} below minimum {self.quality_gate.min_overall_score}")
        
        if critical_issues > self.quality_gate.max_critical_issues:
            failure_reasons.append(f"Critical issues {critical_issues} exceed maximum {self.quality_gate.max_critical_issues}")
        
        if high_issues > self.quality_gate.max_high_issues:
            failure_reasons.append(f"High priority issues {high_issues} exceed maximum {self.quality_gate.max_high_issues}")
        
        if medium_issues > self.quality_gate.max_medium_issues:
            failure_reasons.append(f"Medium priority issues {medium_issues} exceed maximum {self.quality_gate.max_medium_issues}")
        
        if low_issues > self.quality_gate.max_low_issues:
            failure_reasons.append(f"Low priority issues {low_issues} exceed maximum {self.quality_gate.max_low_issues}")
        
        if self.quality_gate.require_security_review and security_score < self.quality_gate.min_security_score:
            failure_reasons.append(f"Security score {security_score} below minimum {self.quality_gate.min_security_score}")
        
        return len(failure_reasons) == 0, failure_reasons
    
    def _generate_result_message(self, passed: bool, failure_reasons: List[str]) -> str:
        """Generate human-readable result message."""
        if passed:
            return "✅ Quality gate passed! PR meets all quality requirements."
        else:
            reasons = "; ".join(failure_reasons)
            return f"❌ Quality gate failed: {reasons}"
    
    def generate_ci_output(self, result: CICDResult) -> Dict[str, Any]:
        """Generate CI/CD platform specific output."""
        if self.platform == CICDPlatform.GITHUB_ACTIONS:
            return self._generate_github_actions_output(result)
        elif self.platform == CICDPlatform.GITLAB_CI:
            return self._generate_gitlab_ci_output(result)
        elif self.platform == CICDPlatform.JENKINS:
            return self._generate_jenkins_output(result)
        else:
            return self._generate_generic_output(result)
    
    def _generate_github_actions_output(self, result: CICDResult) -> Dict[str, Any]:
        """Generate GitHub Actions specific output."""
        # Set GitHub Actions outputs
        github_output = os.getenv('GITHUB_OUTPUT', '/dev/stdout')
        
        outputs = {
            'quality_score': str(result.quality_score),
            'issues_count': str(result.issues_count),
            'critical_issues': str(result.critical_issues),
            'high_issues': str(result.high_issues),
            'gate_passed': str(result.success).lower(),
            'result_message': result.message
        }
        
        # Write to GitHub Actions output file
        with open(github_output, 'a') as f:
            for key, value in outputs.items():
                f.write(f"{key}={value}\n")
        
        return {
            'summary': result.message,
            'quality_score': result.quality_score,
            'issues_breakdown': {
                'critical': result.critical_issues,
                'high': result.high_issues,
                'total': result.issues_count
            },
            'gate_passed': result.success,
            'github_actions_outputs': outputs
        }
    
    def _generate_gitlab_ci_output(self, result: CICDResult) -> Dict[str, Any]:
        """Generate GitLab CI specific output."""
        # GitLab CI uses exit codes and artifacts
        exit_code = 0 if result.success else 1
        
        return {
            'summary': result.message,
            'quality_score': result.quality_score,
            'issues_breakdown': {
                'critical': result.critical_issues,
                'high': result.high_issues,
                'total': result.issues_count
            },
            'gate_passed': result.success,
            'exit_code': exit_code,
            'gitlab_ci_status': 'success' if result.success else 'failed'
        }
    
    def _generate_jenkins_output(self, result: CICDResult) -> Dict[str, Any]:
        """Generate Jenkins specific output."""
        return {
            'summary': result.message,
            'quality_score': result.quality_score,
            'issues_breakdown': {
                'critical': result.critical_issues,
                'high': result.high_issues,
                'total': result.issues_count
            },
            'gate_passed': result.success,
            'jenkins_build_status': 'SUCCESS' if result.success else 'UNSTABLE',
            'test_results': {
                'total': 1,
                'passed': 1 if result.success else 0,
                'failed': 0 if result.success else 1
            }
        }
    
    def _generate_generic_output(self, result: CICDResult) -> Dict[str, Any]:
        """Generate generic CI/CD output."""
        return {
            'summary': result.message,
            'quality_score': result.quality_score,
            'issues_breakdown': {
                'critical': result.critical_issues,
                'high': result.high_issues,
                'total': result.issues_count
            },
            'gate_passed': result.success,
            'details': result.details
        }


def create_github_actions_workflow() -> str:
    """Create GitHub Actions workflow YAML."""
    return """
name: PR Quality Review

on:
  pull_request:
    types: [opened, synchronize, reopened]

jobs:
  quality-review:
    runs-on: ubuntu-latest
    
    steps:
    - name: Checkout code
      uses: actions/checkout@v3
      
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.12'
        
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        
    - name: Run PR Quality Review
      env:
        GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        LLM_MODEL_NAME: mistral
      run: |
        python -c "
        from cicd_integration import CICDIntegrator, CICDPlatform, QualityGate
        
        # Configure quality gate
        quality_gate = QualityGate(
            min_overall_score=70.0,
            max_critical_issues=0,
            max_high_issues=2,
            require_security_review=True,
            min_security_score=80.0
        )
        
        # Run quality check
        integrator = CICDIntegrator(CICDPlatform.GITHUB_ACTIONS, quality_gate)
        result = integrator.run_quality_check('github', '${{ github.repository_owner }}', '${{ github.event.repository.name }}', ${{ github.event.pull_request.number }})
        
        # Generate output
        output = integrator.generate_ci_output(result)
        print(f'Quality Score: {output[\"quality_score\"]}')
        print(f'Gate Passed: {output[\"gate_passed\"]}')
        print(f'Summary: {output[\"summary\"]}')
        
        # Exit with appropriate code
        exit(0 if result.success else 1)
        "
        
    - name: Comment PR with Results
      if: always()
      uses: actions/github-script@v6
      with:
        script: |
          const fs = require('fs');
          const qualityScore = process.env.QUALITY_SCORE || 'N/A';
          const gatePassed = process.env.GATE_PASSED === 'true';
          
          const comment = `## 🤖 Automated Quality Review
          
          **Quality Score:** ${qualityScore}/100
          **Gate Status:** ${gatePassed ? '✅ PASSED' : '❌ FAILED'}
          
          This PR has been automatically reviewed for code quality, security, and best practices.
          ${gatePassed ? 'All quality requirements have been met.' : 'Please address the quality issues before merging.'}
          `;
          
          github.rest.issues.createComment({
            issue_number: context.issue.number,
            owner: context.repo.owner,
            repo: context.repo.repo,
            body: comment
          });
"""


def create_gitlab_ci_config() -> str:
    """Create GitLab CI configuration YAML."""
    return """
stages:
  - quality-review

pr_quality_review:
  stage: quality-review
  image: python:3.12-slim
  
  before_script:
    - pip install -r requirements.txt
    
  script:
    - |
      python -c "
      from cicd_integration import CICDIntegrator, CICDPlatform, QualityGate
      
      # Configure quality gate
      quality_gate = QualityGate(
          min_overall_score=70.0,
          max_critical_issues=0,
          max_high_issues=2,
          require_security_review=True,
          min_security_score=80.0
      )
      
      # Run quality check
      integrator = CICDIntegrator(CICDPlatform.GITLAB_CI, quality_gate)
      result = integrator.run_quality_check('gitlab', '$CI_PROJECT_NAMESPACE', '$CI_PROJECT_NAME', $CI_MERGE_REQUEST_IID)
      
      # Generate output
      output = integrator.generate_ci_output(result)
      echo \"Quality Score: ${output['quality_score']}\"
      echo \"Gate Passed: ${output['gate_passed']}\"
      echo \"Summary: ${output['summary']}\"
      
      # Exit with appropriate code
      exit 0 if result.success else 1
      "
      
  artifacts:
    reports:
      junit: quality-report.xml
    paths:
      - quality-report.xml
    expire_in: 1 week
    
  only:
    - merge_requests
"""


def create_jenkins_pipeline() -> str:
    """Create Jenkins pipeline script."""
    return """
pipeline {
    agent any
    
    stages {
        stage('Quality Review') {
            steps {
                script {
                    sh '''
                        pip install -r requirements.txt
                        
                        python -c "
                        from cicd_integration import CICDIntegrator, CICDPlatform, QualityGate
                        
                        # Configure quality gate
                        quality_gate = QualityGate(
                            min_overall_score=70.0,
                            max_critical_issues=0,
                            max_high_issues=2,
                            require_security_review=True,
                            min_security_score=80.0
                        )
                        
                        # Run quality check
                        integrator = CICDIntegrator(CICDPlatform.JENKINS, quality_gate)
                        result = integrator.run_quality_check('github', '${GITHUB_OWNER}', '${GITHUB_REPO}', ${PR_NUMBER})
                        
                        # Generate output
                        output = integrator.generate_ci_output(result)
                        echo \"Quality Score: ${output['quality_score']}\"
                        echo \"Gate Passed: ${output['gate_passed']}\"
                        echo \"Summary: ${output['summary']}\"
                        
                        # Set build status
                        if not result.success:
                            currentBuild.result = 'UNSTABLE'
                        "
                    '''
                }
            }
        }
    }
    
    post {
        always {
            publishTestResults testResultsPattern: 'quality-report.xml'
        }
    }
}
"""
