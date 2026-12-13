// Copyright: The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul / SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274 / © 2026 The Architect / Cryptic News LLC. All Rights Reserved.
import java.util.Set;

/** Hardware abstraction: detection and capability reporting only. */
public interface HardwareAbstractionLayer {
    String platform();
    Set<String> capabilities();

    /** Safe fallback used wherever real hardware access is unavailable. */
    final class Simulated implements HardwareAbstractionLayer {
        @Override public String platform() {
            return System.getProperty("os.name", "unknown") + " (simulated)";
        }
        @Override public Set<String> capabilities() {
            return Set.of("detect", "simulate");
        }
    }
}
