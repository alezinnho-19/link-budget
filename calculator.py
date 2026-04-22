import math

"""
    Link budget calculation for satellite connectivity.
"""


def calculate_link_budget(
    tx_power_dbm: float = 37,
    tx_losses_db: float = 1,
    tx_antenna_gain_dbi: float = -1,
    frequency_mhz: float = 2300,
    range_km: float = 36000,
    polarization_loss_db: float = 3,
    dish_diameter_m: float = 1,
    dish_efficiency: float = 0.46,
    rx_losses_db: float = 0.3,
    tracking_loss_db: float = 0,
    noise_figure_db: float = 1,
    data_rate_bps: float = 1_000_000,
    required_eb_n0_db: float = 8.6,
) -> dict:
    """
    All dB values are in dB, dBm, or dBi.
    """

    # --- TRANSMIT SIDE ---
    eirp_dbm = tx_power_dbm - tx_losses_db + tx_antenna_gain_dbi

    # --- PATH LOSS ---
    # Wavelength (meters): c / f  →  3e8 / (freq_mhz * 1e6)
    wavelength_m = 3e8 / (frequency_mhz * 1e6)

    # Free Space Path Loss (Friis):
    fspl_db = 32.45 + 20 * math.log10(frequency_mhz) + 20 * math.log10(range_km)

    total_path_loss_db = fspl_db + polarization_loss_db

    # --- RECEIVE SIDE ---
    # Rx antenna gain from dish: G = 10*log10(η * (π*D/λ)²)
    rx_antenna_gain_dbi = 10 * math.log10(dish_efficiency * (math.pi * dish_diameter_m / wavelength_m) ** 2)

    # Beamwidth (degrees): ~70 * λ / D  (rule of thumb)
    beamwidth_deg = 70 * wavelength_m / dish_diameter_m

    # Received signal power
    rx_signal_power_dbm = eirp_dbm - total_path_loss_db + rx_antenna_gain_dbi - rx_losses_db - tracking_loss_db

    # --- NOISE ---
    # Noise temperature from noise figure: T = 290 * (10^(NF/10) - 1)
    noise_temp_k = 290 * (10 ** (noise_figure_db / 10) - 1)

    # Boltzmann's constant: k = 1.38e-23 J/K → in dBm/Hz = 10*log10(k * 290 / 0.001)
    boltzmann_dbm_hz = 10 * math.log10(1.38e-23 * 290 / 1e-3)

    # G/T (dB/K)
    g_over_t_db = rx_antenna_gain_dbi - 10 * math.log10(noise_temp_k)

    # C/kT: spreadsheet =B14-(B16+B17) → rx_power - (noise_figure + boltzmann)
    c_kt_db_hz = rx_signal_power_dbm - (noise_figure_db + boltzmann_dbm_hz)

    # --- DATA RATE & LINK MARGIN ---
    data_rate_db_hz = 10 * math.log10(data_rate_bps)
    combiner_gain_db = 3  # fixed: dual-polarization combiner gain

    # Eb/N0: spreadsheet =B18-B21+B22 → C/kT - data_rate + combiner_gain
    eb_n0_achieved_db = c_kt_db_hz - data_rate_db_hz + combiner_gain_db

    link_margin_db = eb_n0_achieved_db - required_eb_n0_db

    return {
        # Transmit
        "eirp_dbm": round(eirp_dbm, 4),

        # Path
        "wavelength_m": round(wavelength_m, 6),
        "fspl_db": round(fspl_db, 4),
        "total_path_loss_db": round(total_path_loss_db, 4),

        # Receive
        "rx_antenna_gain_dbi": round(rx_antenna_gain_dbi, 4),
        "beamwidth_deg": round(beamwidth_deg, 4),
        "rx_signal_power_dbm": round(rx_signal_power_dbm, 4),

        # Noise
        "noise_temp_k": round(noise_temp_k, 4),
        "boltzmann_dbm_hz": round(boltzmann_dbm_hz, 4),
        "g_over_t_db": round(g_over_t_db, 4),
        "c_kt_db_hz": round(c_kt_db_hz, 4),

        # Link quality
        "data_rate_db_hz": round(data_rate_db_hz, 4),
        "eb_n0_achieved_db": round(eb_n0_achieved_db, 4),
        "required_eb_n0_db": round(required_eb_n0_db, 4),
        "link_margin_db": round(link_margin_db, 4),
        "link_closes": link_margin_db > 0,
    }


if __name__ == "__main__":
    results = calculate_link_budget()