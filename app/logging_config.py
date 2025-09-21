import logging
import logging.config
import sys
import os
import json
from datetime import datetime
from typing import Dict, Any
from pathlib import Path

class ColoredFormatter(logging.Formatter):
    """Colored log formatter for development"""
    
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[32m',     # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',    # Red
        'CRITICAL': '\033[35m', # Magenta
    }
    RESET = '\033[0m'
    
    def format(self, record):
        log_color = self.COLORS.get(record.levelname, self.RESET)
        record.levelname = f"{log_color}{record.levelname}{self.RESET}"
        return super().format(record)

class JSONFormatter(logging.Formatter):
    """JSON log formatter for production"""
    
    def format(self, record):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add exception info if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields
        if hasattr(record, 'user_id'):
            log_entry["user_id"] = record.user_id
        if hasattr(record, 'request_id'):
            log_entry["request_id"] = record.request_id
        if hasattr(record, 'endpoint'):
            log_entry["endpoint"] = record.endpoint
        if hasattr(record, 'duration'):
            log_entry["duration"] = record.duration
        
        return json.dumps(log_entry)

def setup_logging(
    log_level: str = "INFO",
    log_format: str = "colored",
    log_file: str = "logs/app.log",
    enable_file_logging: bool = True
) -> None:
    """Setup application logging configuration"""
    
    # Create logs directory if it doesn't exist
    if enable_file_logging:
        log_dir = Path(log_file).parent
        log_dir.mkdir(parents=True, exist_ok=True)
    
    # Base configuration
    config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "colored": {
                "()": ColoredFormatter,
                "format": "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S"
            },
            "json": {
                "()": JSONFormatter,
            },
            "standard": {
                "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S"
            }
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "level": log_level,
                "formatter": log_format if log_format in ["colored", "json", "standard"] else "colored",
                "stream": sys.stdout
            }
        },
        "loggers": {
            "app": {
                "level": log_level,
                "handlers": ["console"],
                "propagate": False
            },
            "uvicorn": {
                "level": "INFO",
                "handlers": ["console"],
                "propagate": False
            },
            "uvicorn.access": {
                "level": "INFO",
                "handlers": ["console"],
                "propagate": False
            }
        },
        "root": {
            "level": log_level,
            "handlers": ["console"]
        }
    }
    
    # Add file handler if enabled
    if enable_file_logging:
        config["handlers"]["file"] = {
            "class": "logging.handlers.RotatingFileHandler",
            "level": log_level,
            "formatter": "json",
            "filename": log_file,
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5,
            "encoding": "utf-8"
        }
        
        # Add file handler to all loggers
        for logger_config in config["loggers"].values():
            logger_config["handlers"].append("file")
        config["root"]["handlers"].append("file")
    
    # Apply configuration
    logging.config.dictConfig(config)

def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the given name"""
    return logging.getLogger(f"app.{name}")

# Request logging middleware
class RequestLoggingMiddleware:
    """Middleware to log HTTP requests"""
    
    def __init__(self, app, logger: logging.Logger):
        self.app = app
        self.logger = logger
    
    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            start_time = datetime.utcnow()
            
            # Extract request info
            method = scope["method"]
            path = scope["path"]
            query_string = scope.get("query_string", b"").decode()
            client_ip = scope.get("client", ["unknown"])[0]
            
            # Generate request ID
            request_id = f"{int(start_time.timestamp())}-{hash(f'{client_ip}{path}') & 0xfffff:05x}"
            
            # Log request start
            self.logger.info(
                f"{method} {path}",
                extra={
                    "request_id": request_id,
                    "endpoint": f"{method} {path}",
                    "client_ip": client_ip,
                    "query_string": query_string
                }
            )
            
            async def send_wrapper(message):
                if message["type"] == "http.response.start":
                    status_code = message["status"]
                    end_time = datetime.utcnow()
                    duration = (end_time - start_time).total_seconds()
                    
                    # Log response
                    log_level = "ERROR" if status_code >= 400 else "INFO"
                    getattr(self.logger, log_level.lower())(
                        f"{method} {path} - {status_code}",
                        extra={
                            "request_id": request_id,
                            "endpoint": f"{method} {path}",
                            "status_code": status_code,
                            "duration": duration,
                            "client_ip": client_ip
                        }
                    )
                
                await send(message)
            
            await self.app(scope, receive, send_wrapper)
        else:
            await self.app(scope, receive, send)
