"""
Configuration Management for Multi-Platform PR Review Tool

This module provides centralized configuration management for different
git servers, CI/CD platforms, and quality gates.
"""

import os
import json
import yaml
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class ConfigFormat(Enum):
    """Supported configuration formats."""
    JSON = "json"
    YAML = "yaml"
    ENV = "env"


@dataclass
class ServerConfig:
    """Configuration for a git server."""
    name: str
    type: str  # github, gitlab, bitbucket
    base_url: str
    api_version: str
    token_env_var: str
    default_branch: str = "main"
    webhook_secret: Optional[str] = None
    rate_limit: int = 5000  # requests per hour


@dataclass
class QualityGateConfig:
    """Quality gate configuration."""
    min_overall_score: float = 70.0
    max_critical_issues: int = 0
    max_high_issues: int = 2
    max_medium_issues: int = 10
    max_low_issues: int = 50
    require_security_review: bool = True
    min_security_score: float = 80.0
    require_performance_review: bool = False
    min_performance_score: float = 60.0
    custom_rules: List[Dict[str, Any]] = None


@dataclass
class LLMConfig:
    """LLM configuration."""
    model_name: str = "mistral"
    temperature: float = 0.7
    max_tokens: int = 4000
    timeout: int = 30
    retry_attempts: int = 3
    custom_prompts: Dict[str, str] = None


@dataclass
class CICDConfig:
    """CI/CD integration configuration."""
    platform: str  # github_actions, gitlab_ci, jenkins, etc.
    enabled: bool = True
    auto_comment: bool = True
    block_merge: bool = False
    notification_channels: List[str] = None
    custom_workflows: Dict[str, str] = None


@dataclass
class AppConfig:
    """Main application configuration."""
    servers: List[ServerConfig]
    quality_gate: QualityGateConfig
    llm: LLMConfig
    cicd: CICDConfig
    logging_level: str = "INFO"
    debug_mode: bool = False
    cache_enabled: bool = True
    cache_ttl: int = 3600  # seconds


class ConfigManager:
    """Configuration manager for the PR review tool."""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path
        self.config: Optional[AppConfig] = None
        self.logger = logging.getLogger(__name__)
    
    def load_config(self, config_path: Optional[str] = None) -> AppConfig:
        """Load configuration from file or environment."""
        if config_path:
            self.config_path = config_path
        
        if self.config_path and os.path.exists(self.config_path):
            return self._load_from_file(self.config_path)
        else:
            return self._load_from_environment()
    
    def _load_from_file(self, config_path: str) -> AppConfig:
        """Load configuration from file."""
        try:
            with open(config_path, 'r') as f:
                if config_path.endswith('.yaml') or config_path.endswith('.yml'):
                    config_data = yaml.safe_load(f)
                else:
                    config_data = json.load(f)
            
            return self._parse_config_data(config_data)
            
        except Exception as e:
            self.logger.error(f"Failed to load config from file {config_path}: {e}")
            return self._load_from_environment()
    
    def _load_from_environment(self) -> AppConfig:
        """Load configuration from environment variables."""
        self.logger.info("Loading configuration from environment variables")
        
        # Default server configurations
        servers = [
            ServerConfig(
                name="GitHub",
                type="github",
                base_url="https://api.github.com",
                api_version="v3",
                token_env_var="GITHUB_TOKEN"
            ),
            ServerConfig(
                name="GitLab",
                type="gitlab",
                base_url=os.getenv("GITLAB_URL", "https://gitlab.com/api/v4"),
                api_version="v4",
                token_env_var="GITLAB_TOKEN"
            ),
            ServerConfig(
                name="Bitbucket",
                type="bitbucket",
                base_url="https://api.bitbucket.org/2.0",
                api_version="2.0",
                token_env_var="BITBUCKET_TOKEN"
            )
        ]
        
        # Quality gate configuration
        quality_gate = QualityGateConfig(
            min_overall_score=float(os.getenv("QUALITY_MIN_SCORE", "70.0")),
            max_critical_issues=int(os.getenv("QUALITY_MAX_CRITICAL", "0")),
            max_high_issues=int(os.getenv("QUALITY_MAX_HIGH", "2")),
            max_medium_issues=int(os.getenv("QUALITY_MAX_MEDIUM", "10")),
            max_low_issues=int(os.getenv("QUALITY_MAX_LOW", "50")),
            require_security_review=os.getenv("QUALITY_REQUIRE_SECURITY", "true").lower() == "true",
            min_security_score=float(os.getenv("QUALITY_MIN_SECURITY_SCORE", "80.0")),
            require_performance_review=os.getenv("QUALITY_REQUIRE_PERFORMANCE", "false").lower() == "true",
            min_performance_score=float(os.getenv("QUALITY_MIN_PERFORMANCE_SCORE", "60.0"))
        )
        
        # LLM configuration
        llm = LLMConfig(
            model_name=os.getenv("LLM_MODEL_NAME", "mistral"),
            temperature=float(os.getenv("LLM_TEMPERATURE", "0.7")),
            max_tokens=int(os.getenv("LLM_MAX_TOKENS", "4000")),
            timeout=int(os.getenv("LLM_TIMEOUT", "30")),
            retry_attempts=int(os.getenv("LLM_RETRY_ATTEMPTS", "3"))
        )
        
        # CI/CD configuration
        cicd = CICDConfig(
            platform=os.getenv("CICD_PLATFORM", "github_actions"),
            enabled=os.getenv("CICD_ENABLED", "true").lower() == "true",
            auto_comment=os.getenv("CICD_AUTO_COMMENT", "true").lower() == "true",
            block_merge=os.getenv("CICD_BLOCK_MERGE", "false").lower() == "true"
        )
        
        return AppConfig(
            servers=servers,
            quality_gate=quality_gate,
            llm=llm,
            cicd=cicd,
            logging_level=os.getenv("LOG_LEVEL", "INFO"),
            debug_mode=os.getenv("DEBUG_MODE", "false").lower() == "true",
            cache_enabled=os.getenv("CACHE_ENABLED", "true").lower() == "true",
            cache_ttl=int(os.getenv("CACHE_TTL", "3600"))
        )
    
    def _parse_config_data(self, config_data: Dict[str, Any]) -> AppConfig:
        """Parse configuration data into AppConfig object."""
        # Parse servers
        servers = []
        for server_data in config_data.get("servers", []):
            servers.append(ServerConfig(**server_data))
        
        # Parse quality gate
        quality_gate_data = config_data.get("quality_gate", {})
        quality_gate = QualityGateConfig(**quality_gate_data)
        
        # Parse LLM config
        llm_data = config_data.get("llm", {})
        llm = LLMConfig(**llm_data)
        
        # Parse CI/CD config
        cicd_data = config_data.get("cicd", {})
        cicd = CICDConfig(**cicd_data)
        
        # Parse main config
        app_config_data = config_data.get("app", {})
        
        return AppConfig(
            servers=servers,
            quality_gate=quality_gate,
            llm=llm,
            cicd=cicd,
            logging_level=app_config_data.get("logging_level", "INFO"),
            debug_mode=app_config_data.get("debug_mode", False),
            cache_enabled=app_config_data.get("cache_enabled", True),
            cache_ttl=app_config_data.get("cache_ttl", 3600)
        )
    
    def save_config(self, config: AppConfig, config_path: str, format: ConfigFormat = ConfigFormat.YAML) -> None:
        """Save configuration to file."""
        try:
            config_dict = asdict(config)
            
            with open(config_path, 'w') as f:
                if format == ConfigFormat.YAML:
                    yaml.dump(config_dict, f, default_flow_style=False, indent=2)
                else:
                    json.dump(config_dict, f, indent=2)
            
            self.logger.info(f"Configuration saved to {config_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to save config to {config_path}: {e}")
            raise
    
    def get_server_config(self, server_type: str) -> Optional[ServerConfig]:
        """Get configuration for a specific server type."""
        if not self.config:
            self.config = self.load_config()
        
        for server in self.config.servers:
            if server.type.lower() == server_type.lower():
                return server
        
        return None
    
    def validate_config(self, config: AppConfig) -> List[str]:
        """Validate configuration and return any issues."""
        issues = []
        
        # Validate servers
        if not config.servers:
            issues.append("No servers configured")
        
        for server in config.servers:
            if not server.name or not server.type:
                issues.append(f"Server missing name or type: {server}")
            if not server.base_url:
                issues.append(f"Server missing base_url: {server.name}")
            if not server.token_env_var:
                issues.append(f"Server missing token_env_var: {server.name}")
        
        # Validate quality gate
        if config.quality_gate.min_overall_score < 0 or config.quality_gate.min_overall_score > 100:
            issues.append("Quality gate min_overall_score must be between 0 and 100")
        
        if config.quality_gate.min_security_score < 0 or config.quality_gate.min_security_score > 100:
            issues.append("Quality gate min_security_score must be between 0 and 100")
        
        # Validate LLM config
        if config.llm.temperature < 0 or config.llm.temperature > 2:
            issues.append("LLM temperature must be between 0 and 2")
        
        if config.llm.max_tokens <= 0:
            issues.append("LLM max_tokens must be positive")
        
        return issues


def create_default_config() -> AppConfig:
    """Create default configuration."""
    return AppConfig(
        servers=[
            ServerConfig(
                name="GitHub",
                type="github",
                base_url="https://api.github.com",
                api_version="v3",
                token_env_var="GITHUB_TOKEN"
            ),
            ServerConfig(
                name="GitLab",
                type="gitlab",
                base_url="https://gitlab.com/api/v4",
                api_version="v4",
                token_env_var="GITLAB_TOKEN"
            ),
            ServerConfig(
                name="Bitbucket",
                type="bitbucket",
                base_url="https://api.bitbucket.org/2.0",
                api_version="2.0",
                token_env_var="BITBUCKET_TOKEN"
            )
        ],
        quality_gate=QualityGateConfig(),
        llm=LLMConfig(),
        cicd=CICDConfig(platform="github_actions")
    )


def load_config_from_file(config_path: str) -> AppConfig:
    """Convenience function to load configuration from file."""
    manager = ConfigManager()
    return manager.load_config(config_path)


def save_config_to_file(config: AppConfig, config_path: str, format: ConfigFormat = ConfigFormat.YAML) -> None:
    """Convenience function to save configuration to file."""
    manager = ConfigManager()
    manager.save_config(config, config_path, format)
