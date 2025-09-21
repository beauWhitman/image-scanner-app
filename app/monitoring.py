import time
import psutil
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from collections import defaultdict, deque
import logging

logger = logging.getLogger("app.monitoring")

@dataclass
class MetricPoint:
    """Single metric data point"""
    timestamp: datetime
    value: float
    labels: Dict[str, str] = field(default_factory=dict)

@dataclass
class SystemMetrics:
    """System performance metrics"""
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    memory_total_mb: float
    disk_percent: float
    disk_used_gb: float
    disk_total_gb: float
    active_connections: int
    
class MetricsCollector:
    """Collect and store application metrics"""
    
    def __init__(self, retention_hours: int = 24):
        self.retention_hours = retention_hours
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=10000))
        self.counters: Dict[str, int] = defaultdict(int)
        self.gauges: Dict[str, float] = defaultdict(float)
        self.histograms: Dict[str, list] = defaultdict(list)
        self.start_time = datetime.utcnow()
        
    def increment_counter(self, name: str, value: int = 1, labels: Optional[Dict[str, str]] = None):
        """Increment a counter metric"""
        key = self._make_key(name, labels)
        self.counters[key] += value
        self._add_metric_point(name, self.counters[key], labels)
        
    def set_gauge(self, name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Set a gauge metric value"""
        key = self._make_key(name, labels)
        self.gauges[key] = value
        self._add_metric_point(name, value, labels)
        
    def observe_histogram(self, name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Add a value to histogram metric"""
        key = self._make_key(name, labels)
        self.histograms[key].append(value)
        # Keep only recent values (last 1000)
        if len(self.histograms[key]) > 1000:
            self.histograms[key] = self.histograms[key][-1000:]
        self._add_metric_point(name, value, labels)
    
    def _make_key(self, name: str, labels: Optional[Dict[str, str]]) -> str:
        """Create a unique key for metric with labels"""
        if not labels:
            return name
        label_str = ",".join(f"{k}={v}" for k, v in sorted(labels.items()))
        return f"{name}{{{label_str}}}"
    
    def _add_metric_point(self, name: str, value: float, labels: Optional[Dict[str, str]]):
        """Add a metric point to the time series"""
        point = MetricPoint(datetime.utcnow(), value, labels or {})
        self.metrics[name].append(point)
        
    def cleanup_old_metrics(self):
        """Remove metrics older than retention period"""
        cutoff = datetime.utcnow() - timedelta(hours=self.retention_hours)
        
        for metric_name, points in self.metrics.items():
            while points and points[0].timestamp < cutoff:
                points.popleft()
    
    def get_system_metrics(self) -> SystemMetrics:
        """Get current system metrics"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_used_mb = memory.used / (1024 * 1024)
            memory_total_mb = memory.total / (1024 * 1024)
            
            # Disk usage
            disk = psutil.disk_usage('/')
            disk_used_gb = disk.used / (1024 * 1024 * 1024)
            disk_total_gb = disk.total / (1024 * 1024 * 1024)
            
            # Network connections (approximation)
            connections = len(psutil.net_connections(kind='inet'))
            
            return SystemMetrics(
                cpu_percent=cpu_percent,
                memory_percent=memory.percent,
                memory_used_mb=memory_used_mb,
                memory_total_mb=memory_total_mb,
                disk_percent=disk.percent,
                disk_used_gb=disk_used_gb,
                disk_total_gb=disk_total_gb,
                active_connections=connections
            )
        except Exception as e:
            logger.error(f"Error collecting system metrics: {e}")
            return SystemMetrics(0, 0, 0, 0, 0, 0, 0, 0)
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get a summary of all metrics"""
        return {
            "uptime_seconds": (datetime.utcnow() - self.start_time).total_seconds(),
            "total_metrics": len(self.metrics),
            "counters": dict(self.counters),
            "gauges": dict(self.gauges),
            "histogram_counts": {k: len(v) for k, v in self.histograms.items()},
            "system_metrics": self.get_system_metrics().__dict__
        }

class PerformanceMonitor:
    """Monitor application performance"""
    
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics = metrics_collector
        self.request_durations = []
        
    def record_request(self, method: str, endpoint: str, status_code: int, duration: float):
        """Record an HTTP request"""
        labels = {
            "method": method,
            "endpoint": endpoint,
            "status": str(status_code)
        }
        
        # Increment request counter
        self.metrics.increment_counter("http_requests_total", 1, labels)
        
        # Record request duration
        self.metrics.observe_histogram("http_request_duration_seconds", duration, labels)
        
        # Track error rates
        if status_code >= 400:
            self.metrics.increment_counter("http_errors_total", 1, labels)
    
    def record_ml_operation(self, operation: str, duration: float, success: bool):
        """Record an ML operation"""
        labels = {
            "operation": operation,
            "status": "success" if success else "error"
        }
        
        self.metrics.increment_counter("ml_operations_total", 1, labels)
        self.metrics.observe_histogram("ml_operation_duration_seconds", duration, labels)
    
    def record_database_operation(self, operation: str, duration: float, success: bool):
        """Record a database operation"""
        labels = {
            "operation": operation,
            "status": "success" if success else "error"
        }
        
        self.metrics.increment_counter("db_operations_total", 1, labels)
        self.metrics.observe_histogram("db_operation_duration_seconds", duration, labels)

class HealthChecker:
    """Health check for various system components"""
    
    def __init__(self):
        self.checks = {}
        
    def add_check(self, name: str, check_func):
        """Add a health check function"""
        self.checks[name] = check_func
    
    async def run_checks(self) -> Dict[str, Any]:
        """Run all health checks"""
        results = {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "checks": {}
        }
        
        overall_healthy = True
        
        for name, check_func in self.checks.items():
            try:
                start_time = time.time()
                
                if asyncio.iscoroutinefunction(check_func):
                    result = await check_func()
                else:
                    result = check_func()
                
                duration = time.time() - start_time
                
                results["checks"][name] = {
                    "status": "healthy" if result else "unhealthy",
                    "duration_ms": round(duration * 1000, 2),
                    "details": result if isinstance(result, dict) else {}
                }
                
                if not result:
                    overall_healthy = False
                    
            except Exception as e:
                overall_healthy = False
                results["checks"][name] = {
                    "status": "error",
                    "error": str(e),
                    "duration_ms": 0
                }
        
        results["status"] = "healthy" if overall_healthy else "unhealthy"
        return results

# Global instances
metrics_collector = MetricsCollector()
performance_monitor = PerformanceMonitor(metrics_collector)
health_checker = HealthChecker()

# Background task to collect system metrics
async def collect_system_metrics():
    """Background task to collect system metrics periodically"""
    while True:
        try:
            system_metrics = metrics_collector.get_system_metrics()
            
            # Record system metrics
            metrics_collector.set_gauge("system_cpu_percent", system_metrics.cpu_percent)
            metrics_collector.set_gauge("system_memory_percent", system_metrics.memory_percent)
            metrics_collector.set_gauge("system_disk_percent", system_metrics.disk_percent)
            metrics_collector.set_gauge("system_connections", system_metrics.active_connections)
            
            # Cleanup old metrics
            metrics_collector.cleanup_old_metrics()
            
            await asyncio.sleep(30)  # Collect every 30 seconds
            
        except Exception as e:
            logger.error(f"Error in system metrics collection: {e}")
            await asyncio.sleep(60)  # Wait longer if there's an error
