"""VR Monitor collector — polls Windows Exporter and pushes metrics to the API.

Usage:
    python collector.py [config.yaml]
"""

import asyncio
import logging
import re
import sys
import time
from pathlib import Path

import httpx
import yaml


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

log = logging.getLogger("collector")


METRIC_LINE = re.compile(
    r'^(?P<name>[a-zA-Z_:][a-zA-Z0-9_:]*)'
    r'(\{(?P<labels>[^}]*)\})?'
    r'\s+(?P<value>[-\d.eE+]+)\s*$'
)


def parse_prometheus_text(text: str) -> list[dict]:
    """Parse Prometheus exposition format."""

    samples = []

    for line in text.splitlines():
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        match = METRIC_LINE.match(line)

        if not match:
            continue

        labels = {}

        if match.group("labels"):
            for pair in match.group("labels").split(","):
                if "=" not in pair:
                    continue

                key, _, value = pair.partition("=")

                labels[key.strip()] = value.strip().strip('"')

        try:
            value = float(match.group("value"))
        except ValueError:
            continue

        samples.append(
            {
                "name": match.group("name"),
                "labels": labels,
                "value": value,
            }
        )

    return samples


def find(
    samples: list[dict],
    name: str,
    **label_filters,
) -> list[dict]:
    """Find Prometheus samples by metric name and labels."""

    return [
        sample
        for sample in samples
        if sample["name"] == name
        and all(
            sample["labels"].get(key) == value
            for key, value in label_filters.items()
        )
    ]


def find_first(
    samples: list[dict],
    names: list[str],
    **label_filters,
) -> dict | None:
    """Find first sample matching one of several metric names."""

    for name in names:
        results = find(samples, name, **label_filters)

        if results:
            return results[0]

    return None


def _cpu_percent(
    idle_total: float,
    all_total: float,
    previous: dict | None,
) -> float | None:
    """Calculate CPU usage using two consecutive samples."""

    if not previous:
        return None

    previous_all = previous.get("all_total", 0)
    previous_idle = previous.get("idle_total", 0)

    total_delta = all_total - previous_all
    idle_delta = idle_total - previous_idle

    if total_delta <= 0:
        return None

    cpu_percent = 100 * (
        1 - (idle_delta / total_delta)
    )

    return round(
        max(0, min(100, cpu_percent)),
        1,
    )


def calculate_uptime(
    samples: list[dict],
) -> float | None:
    """
    Calculate Windows uptime.

    windows_system_system_up_time:
        Windows Exporter system uptime metric, when available.

    windows_system_boot_time_timestamp:
        Unix timestamp of system boot.
    """

    uptime = find_first(
        samples,
        [
            "windows_system_system_up_time",
            "windows_system_uptime_seconds",
        ],
    )

    if uptime:
        return round(
            max(0, uptime["value"]),
            0,
        )

    boot_time = find_first(
        samples,
        [
            "windows_system_boot_time_timestamp",
        ],
    )

    if boot_time:
        return round(
            max(0, time.time() - boot_time["value"]),
            0,
        )

    return None


def calculate_network(
    samples: list[dict],
    previous: dict | None,
) -> tuple[float | None, float | None, dict]:
    """
    Calculate network RX/TX bytes per second.

    Uses windows_net_bytes_received_total and
    windows_net_bytes_sent_total when available.
    """

    rx_samples = find(
        samples,
        "windows_net_bytes_received_total",
    )

    tx_samples = find(
        samples,
        "windows_net_bytes_sent_total",
    )

    rx_total = sum(
        sample["value"]
        for sample in rx_samples
        if sample["labels"].get("nic") != "Loopback Pseudo-Interface"
    )

    tx_total = sum(
        sample["value"]
        for sample in tx_samples
        if sample["labels"].get("nic") != "Loopback Pseudo-Interface"
    )

    network_rx = None
    network_tx = None

    if previous:
        previous_rx = previous.get("network_rx_total")
        previous_tx = previous.get("network_tx_total")
        previous_time = previous.get("network_timestamp")

        if (
            previous_rx is not None
            and previous_tx is not None
            and previous_time is not None
        ):
            elapsed = time.time() - previous_time

            if elapsed > 0:
                if rx_total >= previous_rx:
                    network_rx = round(
                        (rx_total - previous_rx) / elapsed,
                        2,
                    )

                if tx_total >= previous_tx:
                    network_tx = round(
                        (tx_total - previous_tx) / elapsed,
                        2,
                    )

    network_state = {
        "network_rx_total": rx_total,
        "network_tx_total": tx_total,
        "network_timestamp": time.time(),
    }

    return (
        network_rx,
        network_tx,
        network_state,
    )


def compute_windows_metrics(
    samples: list[dict],
    previous: dict | None,
) -> tuple[dict, dict]:
    """
    Compute Windows metrics from windows_exporter.
    """

    # ---------------------------------------------------------
    # CPU
    # ---------------------------------------------------------

    idle_samples = find(
        samples,
        "windows_cpu_time_total",
        mode="idle",
    )

    all_cpu_samples = find(
        samples,
        "windows_cpu_time_total",
    )

    idle_total = sum(
        sample["value"]
        for sample in idle_samples
    )

    all_total = sum(
        sample["value"]
        for sample in all_cpu_samples
    )

    cpu_percent = _cpu_percent(
        idle_total,
        all_total,
        previous,
    )

    # ---------------------------------------------------------
    # RAM
    # ---------------------------------------------------------

    mem_total = find_first(
        samples,
        [
            "windows_memory_physical_total_bytes",
        ],
    )

    mem_free = find_first(
        samples,
        [
            "windows_memory_physical_free_bytes",
        ],
    )

    ram_percent = None
    ram_total_gb = None

    if mem_total and mem_total["value"] > 0:

        ram_total_gb = round(
            mem_total["value"] / 1024**3,
            1,
        )

        if mem_free:

            ram_percent = round(
                100
                * (
                    1
                    - (
                        mem_free["value"]
                        / mem_total["value"]
                    )
                ),
                1,
            )

    # ---------------------------------------------------------
    # DISK
    # ---------------------------------------------------------

    disk_size = find(
        samples,
        "windows_logical_disk_size_bytes",
        volume="C:",
    )

    disk_free = find(
        samples,
        "windows_logical_disk_free_bytes",
        volume="C:",
    )

    disk_percent = None
    disk_total_gb = None

    if disk_size and disk_size[0]["value"] > 0:

        disk_total_gb = round(
            disk_size[0]["value"] / 1024**3,
            1,
        )

        if disk_free:

            disk_percent = round(
                100
                * (
                    1
                    - (
                        disk_free[0]["value"]
                        / disk_size[0]["value"]
                    )
                ),
                1,
            )

    # ---------------------------------------------------------
    # UPTIME
    # ---------------------------------------------------------

    uptime_seconds = calculate_uptime(
        samples,
    )

    # ---------------------------------------------------------
    # NETWORK
    # ---------------------------------------------------------

    network_rx_bytes_sec, network_tx_bytes_sec, network_state = (
        calculate_network(
            samples,
            previous,
        )
    )

    # ---------------------------------------------------------
    # RESULT
    # ---------------------------------------------------------

    metrics = {
        "cpu_percent": cpu_percent,
        "ram_percent": ram_percent,
        "disk_percent": disk_percent,
        "ram_total_gb": ram_total_gb,
        "disk_total_gb": disk_total_gb,
        "uptime_seconds": uptime_seconds,
        "network_rx_bytes_sec": network_rx_bytes_sec,
        "network_tx_bytes_sec": network_tx_bytes_sec,
    }

    new_state = {
        "idle_total": idle_total,
        "all_total": all_total,
        **network_state,
    }

    return metrics, new_state


async def poll_server(
    client: httpx.AsyncClient,
    server: dict,
    state: dict,
    config: dict,
) -> None:

    hostname = server["hostname"]

    try:

        response = await client.get(
            server["exporter_url"],
            timeout=5,
        )

        response.raise_for_status()

        samples = parse_prometheus_text(
            response.text,
        )

        if server["type"] == "windows_exporter":

            metrics, new_state = compute_windows_metrics(
                samples,
                state.get(hostname),
            )

        else:

            # Linux support can be added here later.
            log.warning(
                "Unsupported server type '%s' for %s",
                server["type"],
                hostname,
            )

            metrics = {
                "cpu_percent": None,
                "ram_percent": None,
                "disk_percent": None,
                "ram_total_gb": None,
                "disk_total_gb": None,
                "uptime_seconds": None,
                "network_rx_bytes_sec": None,
                "network_tx_bytes_sec": None,
            }

            new_state = {}

        state[hostname] = new_state

        payload = {
            "hostname": hostname,
            "reachable": True,
            **metrics,
        }

        log.info(
            "Metrics collected for %s | "
            "CPU=%s%% RAM=%s%% Disk=%s%% "
            "Uptime=%ss RX=%s B/s TX=%s B/s",
            hostname,
            metrics["cpu_percent"],
            metrics["ram_percent"],
            metrics["disk_percent"],
            metrics["uptime_seconds"],
            metrics["network_rx_bytes_sec"],
            metrics["network_tx_bytes_sec"],
        )

    except (
        httpx.HTTPError,
        OSError,
    ) as exc:

        log.warning(
            "Failed to reach %s: %s",
            hostname,
            exc,
        )

        payload = {
            "hostname": hostname,
            "reachable": False,
        }

    try:

        response = await client.post(
            f"{config['api']['base_url']}"
            "/api/v1/internal/metrics/ingest",
            json=payload,
            headers={
                "X-Service-Token": config[
                    "api"
                ][
                    "service_token"
                ],
            },
            timeout=5,
        )

        response.raise_for_status()

    except httpx.HTTPError as exc:

        log.error(
            "Failed to push metrics for %s: %s",
            hostname,
            exc,
        )


async def main(
    config_path: str,
) -> None:

    config = yaml.safe_load(
        Path(config_path).read_text(
            encoding="utf-8",
        )
    )

    interval = config.get(
        "poll_interval_seconds",
        10,
    )

    state: dict = {}

    log.info(
        "Starting collector: %d server(s), "
        "polling every %ds",
        len(config["servers"]),
        interval,
    )

    async with httpx.AsyncClient() as client:

        while True:

            await asyncio.gather(
                *(
                    poll_server(
                        client,
                        server,
                        state,
                        config,
                    )
                    for server in config["servers"]
                )
            )

            await asyncio.sleep(
                interval,
            )


if __name__ == "__main__":

    config_file = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "config.yaml"
    )

    asyncio.run(
        main(config_file),
    )