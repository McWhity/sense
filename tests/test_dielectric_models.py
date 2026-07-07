import unittest
import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)) + os.sep + "..")

import numpy as np

from sense.dielectric.topp80 import Topp80
from sense.dielectric.dobson85 import Dobson85
from sense.dielectric.halikainen85 import Hallikainen85
from sense.dielectric.mironov2013 import Mironov2013
from sense.dielectric.epsmodel import EpsModel


class TestTopp80(unittest.TestCase):
    """Test suite for Topp et al. (1980) dielectric mixing model."""

    def test_topp80_basic_initialization(self):
        """Test basic initialization with valid parameters."""
        model = Topp80(mv=0.3)
        self.assertIsNotNone(model.eps)
        self.assertIsInstance(model.eps, complex)

    def test_topp80_dry_soil(self):
        """Test Topp model with dry soil (mv=0)."""
        model = Topp80(mv=0.0)
        # At mv=0, eps should be close to 3.03
        self.assertAlmostEqual(np.real(model.eps), 3.03, places=2)
        self.assertAlmostEqual(np.imag(model.eps), 0.0, places=10)

    def test_topp80_saturated_soil(self):
        """Test Topp model with saturated soil (mv=1.0)."""
        model = Topp80(mv=1.0)
        # At mv=1.0, should give water-like permittivity (~80)
        # e1 = 3.03 + 9.3*1 + 146.0*1 - 76.7*1 = 81.63
        expected_e1 = 3.03 + 9.3 + 146.0 - 76.7
        self.assertAlmostEqual(np.real(model.eps), expected_e1, places=2)

    def test_topp80_range_values(self):
        """Test Topp model with various moisture values."""
        mv_values = np.linspace(0.0, 1.0, 5)
        for mv in mv_values:
            model = Topp80(mv=mv)
            # Should always return a complex number
            self.assertIsInstance(model.eps, complex)
            # Real part should be positive and reasonable
            self.assertGreater(np.real(model.eps), 0.0)
            # Imaginary part should be zero (no loss model)
            self.assertAlmostEqual(np.imag(model.eps), 0.0, places=10)

    def test_topp80_requires_mv(self):
        """Test that Topp model requires volumetric moisture."""
        with self.assertRaises(AssertionError):
            Topp80(mv=None)

    def test_topp80_invalid_mv_negative(self):
        """Test that Topp model rejects negative moisture."""
        with self.assertRaises(AssertionError):
            Topp80(mv=-0.1)

    def test_topp80_invalid_mv_over_one(self):
        """Test that Topp model rejects moisture > 1."""
        with self.assertRaises(AssertionError):
            Topp80(mv=1.5)

    def test_topp80_no_frequency_dependence(self):
        """Test that Topp model does not depend on frequency."""
        model1 = Topp80(mv=0.25, freq=1.0)
        model2 = Topp80(mv=0.25, freq=10.0)
        # Both should give the same result (Topp doesn't use freq)
        self.assertAlmostEqual(model1.eps, model2.eps, places=10)


class TestDobson85(unittest.TestCase):
    """Test suite for Dobson et al. (1985) dielectric mixing model."""

    def setUp(self):
        """Set up standard parameters for Dobson model tests."""
        self.clay = 0.2
        self.sand = 0.6
        self.mv = 0.3
        self.freq = 5.0  # GHz
        self.bulk = 1.65

    def test_dobson85_basic_initialization(self):
        """Test basic initialization with valid parameters."""
        model = Dobson85(
            clay=self.clay,
            sand=self.sand,
            mv=self.mv,
            freq=self.freq,
            bulk=self.bulk
        )
        self.assertIsNotNone(model.eps)
        self.assertIsInstance(model.eps, complex)

    def test_dobson85_requires_clay(self):
        """Test that Dobson model requires clay content."""
        with self.assertRaises(AssertionError):
            Dobson85(
                clay=None,
                sand=self.sand,
                mv=self.mv,
                freq=self.freq,
                bulk=self.bulk
            )

    def test_dobson85_requires_sand(self):
        """Test that Dobson model requires sand content."""
        with self.assertRaises(AssertionError):
            Dobson85(
                clay=self.clay,
                sand=None,
                mv=self.mv,
                freq=self.freq,
                bulk=self.bulk
            )

    def test_dobson85_requires_freq(self):
        """Test that Dobson model requires frequency."""
        with self.assertRaises(AssertionError):
            Dobson85(
                clay=self.clay,
                sand=self.sand,
                mv=self.mv,
                freq=None,
                bulk=self.bulk
            )

    def test_dobson85_requires_mv(self):
        """Test that Dobson model requires volumetric moisture."""
        with self.assertRaises(AssertionError):
            Dobson85(
                clay=self.clay,
                sand=self.sand,
                mv=None,
                freq=self.freq,
                bulk=self.bulk
            )

    def test_dobson85_requires_bulk(self):
        """Test that Dobson model requires bulk density."""
        with self.assertRaises(AssertionError):
            Dobson85(
                clay=self.clay,
                sand=self.sand,
                mv=self.mv,
                freq=self.freq,
                bulk=None
            )

    def test_dobson85_invalid_clay_negative(self):
        """Test that Dobson model rejects negative clay."""
        with self.assertRaises(AssertionError):
            Dobson85(
                clay=-0.1,
                sand=self.sand,
                mv=self.mv,
                freq=self.freq,
                bulk=self.bulk
            )

    def test_dobson85_invalid_clay_over_one(self):
        """Test that Dobson model rejects clay > 1."""
        with self.assertRaises(AssertionError):
            Dobson85(
                clay=1.5,
                sand=self.sand,
                mv=self.mv,
                freq=self.freq,
                bulk=self.bulk
            )

    def test_dobson85_invalid_sand_over_one(self):
        """Test that Dobson model rejects sand > 1."""
        with self.assertRaises(AssertionError):
            Dobson85(
                clay=self.clay,
                sand=1.5,
                mv=self.mv,
                freq=self.freq,
                bulk=self.bulk
            )

    def test_dobson85_dry_soil(self):
        """Test Dobson model with dry soil (mv=0)."""
        model = Dobson85(
            clay=self.clay,
            sand=self.sand,
            mv=0.0,
            freq=self.freq,
            bulk=self.bulk
        )
        # Real part should be low for dry soil
        self.assertGreater(np.real(model.eps), 1.0)
        self.assertLess(np.real(model.eps), 10.0)

    def test_dobson85_saturated_soil(self):
        """Test Dobson model with saturated soil (mv=1.0)."""
        model = Dobson85(
            clay=self.clay,
            sand=self.sand,
            mv=1.0,
            freq=self.freq,
            bulk=self.bulk
        )
        # Real part should be high for saturated soil
        self.assertGreater(np.real(model.eps), 15.0)

    def test_dobson85_frequency_range(self):
        """Test Dobson model across frequency range."""
        frequencies = [1.0, 5.0, 10.0, 18.0]
        for freq in frequencies:
            model = Dobson85(
                clay=self.clay,
                sand=self.sand,
                mv=self.mv,
                freq=freq,
                bulk=self.bulk
            )
            # Should always return positive real permittivity
            self.assertGreater(np.real(model.eps), 0.0)
            # Should have imaginary part (loss)
            self.assertGreaterEqual(np.imag(model.eps), 0.0)

    def test_dobson85_computed_sigma(self):
        """Test that conductivity is computed correctly."""
        model = Dobson85(
            clay=self.clay,
            sand=self.sand,
            mv=self.mv,
            freq=self.freq,
            bulk=self.bulk
        )
        # Sigma should be computed from texture and bulk
        expected_sigma = -1.645 + 1.939 * self.bulk - 2.256 * self.sand + 1.594 * self.clay
        self.assertAlmostEqual(model.sigma, expected_sigma, places=5)

    def test_dobson85_water_permittivity(self):
        """Test that water permittivity is computed."""
        model = Dobson85(
            clay=self.clay,
            sand=self.sand,
            mv=self.mv,
            freq=self.freq,
            bulk=self.bulk
        )
        # Water permittivity should be reasonable
        self.assertIsNotNone(model.ew)
        self.assertGreater(np.real(model.ew), 30.0)
        self.assertLess(np.real(model.ew), 90.0)


class TestHallikainen85(unittest.TestCase):
    """Test suite for Hallikainen et al. (1985) dielectric mixing model."""

    def setUp(self):
        """Set up standard parameters for Hallikainen model tests."""
        self.clay = 0.2
        self.sand = 0.6
        self.mv = 0.3
        self.freq = 5.0  # GHz (one of the experimental frequencies)
        self.bulk = 1.65

    def test_hallikainen85_basic_initialization(self):
        """Test basic initialization with valid parameters."""
        model = Hallikainen85(
            clay=self.clay,
            sand=self.sand,
            mv=self.mv,
            freq=self.freq,
            bulk=self.bulk
        )
        self.assertIsNotNone(model.eps)
        self.assertIsInstance(model.eps, complex)

    def test_hallikainen85_requires_clay(self):
        """Test that Hallikainen model requires clay content."""
        with self.assertRaises(AssertionError):
            Hallikainen85(
                clay=None,
                sand=self.sand,
                mv=self.mv,
                freq=self.freq,
                bulk=self.bulk
            )

    def test_hallikainen85_requires_sand(self):
        """Test that Hallikainen model requires sand content."""
        with self.assertRaises(AssertionError):
            Hallikainen85(
                clay=self.clay,
                sand=None,
                mv=self.mv,
                freq=self.freq,
                bulk=self.bulk
            )

    def test_hallikainen85_requires_freq(self):
        """Test that Hallikainen model requires frequency."""
        with self.assertRaises(AssertionError):
            Hallikainen85(
                clay=self.clay,
                sand=self.sand,
                mv=self.mv,
                freq=None,
                bulk=self.bulk
            )

    def test_hallikainen85_requires_mv(self):
        """Test that Hallikainen model requires volumetric moisture."""
        with self.assertRaises(AssertionError):
            Hallikainen85(
                clay=self.clay,
                sand=self.sand,
                mv=None,
                freq=self.freq,
                bulk=self.bulk
            )

    def test_hallikainen85_requires_bulk(self):
        """Test that Hallikainen model requires bulk density."""
        with self.assertRaises(AssertionError):
            Hallikainen85(
                clay=self.clay,
                sand=self.sand,
                mv=self.mv,
                freq=self.freq,
                bulk=None
            )

    def test_hallikainen85_experimental_frequencies(self):
        """Test Hallikainen model at all experimental frequencies."""
        experimental_freqs = [1.4, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0]
        for freq in experimental_freqs:
            model = Hallikainen85(
                clay=self.clay,
                sand=self.sand,
                mv=self.mv,
                freq=freq,
                bulk=self.bulk
            )
            self.assertIsNotNone(model.eps)
            self.assertGreater(np.real(model.eps), 0.0)

    def test_hallikainen85_interpolated_frequency(self):
        """Test Hallikainen model at non-experimental frequency (should use closest)."""
        # Use a frequency not in the table - should trigger warning and use closest
        model = Hallikainen85(
            clay=self.clay,
            sand=self.sand,
            mv=self.mv,
            freq=5.5,  # Between 4.0 and 6.0
            bulk=self.bulk
        )
        self.assertIsNotNone(model.eps)
        self.assertGreater(np.real(model.eps), 0.0)

    def test_hallikainen85_dry_soil(self):
        """Test Hallikainen model with dry soil (mv=0)."""
        model = Hallikainen85(
            clay=self.clay,
            sand=self.sand,
            mv=0.0,
            freq=self.freq,
            bulk=self.bulk
        )
        # Real part should be low for dry soil
        self.assertGreater(np.real(model.eps), 1.0)
        self.assertLess(np.real(model.eps), 10.0)

    def test_hallikainen85_saturated_soil(self):
        """Test Hallikainen model with saturated soil (mv=1.0)."""
        model = Hallikainen85(
            clay=self.clay,
            sand=self.sand,
            mv=1.0,
            freq=self.freq,
            bulk=self.bulk
        )
        # Real part should be high for saturated soil
        self.assertGreater(np.real(model.eps), 15.0)

    def test_hallikainen85_clay_content_effect(self):
        """Test that increasing clay content affects permittivity."""
        model_low_clay = Hallikainen85(
            clay=0.1,
            sand=self.sand,
            mv=self.mv,
            freq=self.freq,
            bulk=self.bulk
        )
        model_high_clay = Hallikainen85(
            clay=0.4,
            sand=self.sand,
            mv=self.mv,
            freq=self.freq,
            bulk=self.bulk
        )
        # Different clay content should affect the result
        self.assertNotAlmostEqual(
            np.real(model_low_clay.eps),
            np.real(model_high_clay.eps),
            places=3
        )

    def test_hallikainen85_sand_content_effect(self):
        """Test that sand content affects permittivity."""
        model_low_sand = Hallikainen85(
            clay=self.clay,
            sand=0.2,
            mv=self.mv,
            freq=self.freq,
            bulk=self.bulk
        )
        model_high_sand = Hallikainen85(
            clay=self.clay,
            sand=0.8,
            mv=self.mv,
            freq=self.freq,
            bulk=self.bulk
        )
        # Different sand content should affect the result
        self.assertNotAlmostEqual(
            np.real(model_low_sand.eps),
            np.real(model_high_sand.eps),
            places=3
        )


class TestMironov2013(unittest.TestCase):
    """Test suite for Mironov et al. (2013) dielectric mixing model."""

    def setUp(self):
        """Set up standard parameters for Mironov model tests."""
        self.clay = 0.2
        self.sand = 0.6
        self.mv = 0.3
        self.freq = 5.0  # GHz
        self.bulk = 1.65

    def test_mironov2013_basic_initialization(self):
        """Test basic initialization with valid parameters."""
        model = Mironov2013(
            clay=self.clay,
            sand=self.sand,
            mv=self.mv,
            freq=self.freq,
            bulk=self.bulk
        )
        self.assertIsNotNone(model.eps)
        self.assertIsInstance(model.eps, complex)

    def test_mironov2013_requires_clay(self):
        """Test that Mironov model requires clay content."""
        with self.assertRaises(AssertionError):
            Mironov2013(
                clay=None,
                sand=self.sand,
                mv=self.mv,
                freq=self.freq,
                bulk=self.bulk
            )

    def test_mironov2013_requires_sand(self):
        """Test that Mironov model requires sand content."""
        with self.assertRaises(AssertionError):
            Mironov2013(
                clay=self.clay,
                sand=None,
                mv=self.mv,
                freq=self.freq,
                bulk=self.bulk
            )

    def test_mironov2013_requires_freq(self):
        """Test that Mironov model requires frequency."""
        with self.assertRaises(AssertionError):
            Mironov2013(
                clay=self.clay,
                sand=self.sand,
                mv=self.mv,
                freq=None,
                bulk=self.bulk
            )

    def test_mironov2013_requires_mv(self):
        """Test that Mironov model requires volumetric moisture."""
        with self.assertRaises(AssertionError):
            Mironov2013(
                clay=self.clay,
                sand=self.sand,
                mv=None,
                freq=self.freq,
                bulk=self.bulk
            )

    def test_mironov2013_requires_bulk(self):
        """Test that Mironov model requires bulk density."""
        with self.assertRaises(AssertionError):
            Mironov2013(
                clay=self.clay,
                sand=self.sand,
                mv=self.mv,
                freq=self.freq,
                bulk=None
            )

    def test_mironov2013_default_parameters(self):
        """Test that Mironov model has default M_t1 and M_t2 parameters."""
        model = Mironov2013(
            clay=self.clay,
            sand=self.sand,
            mv=self.mv,
            freq=self.freq,
            bulk=self.bulk
        )
        # Check default parameters
        self.assertAlmostEqual(model.M_t1, 0.176, places=3)
        self.assertAlmostEqual(model.M_t2, 0.310, places=3)

    def test_mironov2013_custom_parameters(self):
        """Test Mironov model with custom M_t1 and M_t2 parameters."""
        model = Mironov2013(
            clay=self.clay,
            sand=self.sand,
            mv=self.mv,
            freq=self.freq,
            bulk=self.bulk,
            M_t1=0.15,
            M_t2=0.35
        )
        self.assertAlmostEqual(model.M_t1, 0.15, places=3)
        self.assertAlmostEqual(model.M_t2, 0.35, places=3)

    def test_mironov2013_dry_soil(self):
        """Test Mironov model with dry soil (mv=0)."""
        model = Mironov2013(
            clay=self.clay,
            sand=self.sand,
            mv=0.0,
            freq=self.freq,
            bulk=self.bulk
        )
        # Real part should be low for dry soil
        self.assertGreater(np.real(model.eps), 1.0)
        self.assertLess(np.real(model.eps), 10.0)

    def test_mironov2013_saturated_soil(self):
        """Test Mironov model with saturated soil (mv=1.0)."""
        model = Mironov2013(
            clay=self.clay,
            sand=self.sand,
            mv=1.0,
            freq=self.freq,
            bulk=self.bulk
        )
        # Real part should be high for saturated soil
        self.assertGreater(np.real(model.eps), 15.0)

    def test_mironov2013_frequency_dependence(self):
        """Test Mironov model across frequency range (0.2 to 14.8 GHz)."""
        frequencies = [0.2, 1.0, 5.0, 10.0, 14.8]
        eps_list = []
        for freq in frequencies:
            model = Mironov2013(
                clay=self.clay,
                sand=self.sand,
                mv=self.mv,
                freq=freq,
                bulk=self.bulk
            )
            eps_list.append(model.eps)
            # Should always return positive real permittivity
            self.assertGreater(np.real(model.eps), 0.0)
            # Should have imaginary part (loss)
            self.assertGreaterEqual(np.imag(model.eps), 0.0)
        
        # Results should change with frequency (not all the same)
        real_parts = [np.real(eps) for eps in eps_list]
        self.assertFalse(np.allclose(real_parts, real_parts[0]))

    def test_mironov2013_moisture_regimes(self):
        """Test Mironov model across three moisture regimes (M_t1, M_t2)."""
        M_t1 = 0.176
        M_t2 = 0.310
        
        # Regime 1: M <= M_t1 (bound water)
        model1 = Mironov2013(
            clay=self.clay,
            sand=self.sand,
            mv=M_t1 * 0.5,
            freq=self.freq,
            bulk=self.bulk
        )
        
        # Regime 2: M_t1 < M <= M_t2 (bound + tightly bound water)
        model2 = Mironov2013(
            clay=self.clay,
            sand=self.sand,
            mv=(M_t1 + M_t2) / 2,
            freq=self.freq,
            bulk=self.bulk
        )
        
        # Regime 3: M > M_t2 (all three water types)
        model3 = Mironov2013(
            clay=self.clay,
            sand=self.sand,
            mv=M_t2 * 1.5,
            freq=self.freq,
            bulk=self.bulk
        )
        
        # All should be valid
        for model in [model1, model2, model3]:
            self.assertIsNotNone(model.eps)
            self.assertGreater(np.real(model.eps), 0.0)

    def test_mironov2013_spectroscopic_parameters(self):
        """Test that Mironov model initializes spectroscopic parameters."""
        model = Mironov2013(
            clay=self.clay,
            sand=self.sand,
            mv=self.mv,
            freq=self.freq,
            bulk=self.bulk
        )
        # Check that parameters are initialized
        self.assertIn('b', model.params)
        self.assertIn('t', model.params)
        self.assertIn('u', model.params)
        
        for water_type in ['b', 't', 'u']:
            self.assertIn('eps_0L', model.params[water_type])
            self.assertIn('eps_0H', model.params[water_type])
            self.assertIn('tau_L', model.params[water_type])
            self.assertIn('tau_H', model.params[water_type])
            self.assertIn('sigma', model.params[water_type])


class TestEpsModelBase(unittest.TestCase):
    """Test suite for base EpsModel class validation."""

    def test_epsmodel_validates_bulk_density_min(self):
        """Test that bulk density is validated (min limit)."""
        with self.assertRaises(AssertionError):
            Dobson85(mv=0.3, bulk=0.05)

    def test_epsmodel_validates_bulk_density_max(self):
        """Test that bulk density is validated (max limit)."""
        with self.assertRaises(AssertionError):
            Dobson85(mv=0.3, bulk=3.5)

    def test_epsmodel_validates_moisture_min(self):
        """Test that moisture is validated (min limit)."""
        with self.assertRaises(AssertionError):
            Topp80(mv=-0.01)

    def test_epsmodel_validates_moisture_max(self):
        """Test that moisture is validated (max limit)."""
        with self.assertRaises(AssertionError):
            Topp80(mv=1.01)

    def test_epsmodel_validates_frequency_positive(self):
        """Test that frequency must be positive."""
        with self.assertRaises(AssertionError):
            Dobson85(mv=0.3, freq=-1.0)

    def test_epsmodel_validates_frequency_zero(self):
        """Test that frequency cannot be zero."""
        with self.assertRaises(AssertionError):
           Dobson85(mv=0.3, freq=0.0)

    def test_epsmodel_freq_to_angular_freq_conversion(self):
        """Test that frequency is correctly converted to angular frequency."""
        model = Dobson85(mv=0.3, freq=1.0, clay=0.2, sand=0.6, bulk=1.65)
        # freq=1.0 GHz should give f = 1e9 Hz
        self.assertAlmostEqual(model.f, 1e9, places=0)
        # omega = 2*pi*f
        expected_omega = 2 * np.pi * 1e9
        self.assertAlmostEqual(model.omega, expected_omega, places=-3)

    def test_epsmodel_array_frequency(self):
        """Test that model accepts array of frequencies."""
        freqs = np.array([1.0, 5.0, 10.0])
        model = Dobson85(mv=0.3, clay=0.2, sand=0.6, bulk=1.65, freq=freqs)
        np.testing.assert_array_almost_equal(model.f, freqs * 1e9)

    def test_epsmodel_temp_default(self):
        """Test that temperature defaults to 23°C."""
        model = Dobson85(mv=0.3, freq=5.0, clay=0.2, sand=0.6, bulk=1.65)
        self.assertEqual(model.temp, 23.0)

    def test_epsmodel_temp_custom(self):
        """Test that custom temperature can be set."""
        model = Dobson85(mv=0.3, temp=10.0, freq=5.0, clay=0.2, sand=0.6, bulk=1.65)
        self.assertEqual(model.temp, 10.0)

    def test_epsmodel_bulk_default(self):
        """Test that bulk density defaults to 1.65 g/cm³."""
        model = Dobson85(mv=0.3, clay=0.2, sand=0.6, freq=5.0)
        self.assertEqual(model.bulk, 1.65)

    def test_epsmodel_conductivity_calculation(self):
        """Test soil conductivity calculation."""
        clay = 0.2
        sand = 0.6
        bulk = 1.65
        
        model = Dobson85(
            clay=clay,
            sand=sand,
            mv=0.3,
            freq=5.0,
            bulk=bulk
        )
        
        expected_sigma = -1.645 + 1.939 * bulk - 2.256 * sand + 1.594 * clay
        self.assertAlmostEqual(model.sigma, expected_sigma, places=5)

    def test_epsmodel_eps_inf_constant(self):
        """Test that high-frequency water permittivity is set correctly."""
        model = Topp80(mv=0.3)
        # Should be 4.9 based on Lane and Saxton 1952
        self.assertEqual(model.eps_inf, 4.9)


class TestModelComparisons(unittest.TestCase):
    """Test comparisons between different models."""

    def setUp(self):
        """Set up standard parameters for model comparisons."""
        self.clay = 0.2
        self.sand = 0.6
        self.mv = 0.3
        self.freq = 5.0
        self.bulk = 1.65

    def test_models_reasonable_permittivity_range(self):
        """Test that all models give permittivity in reasonable range."""
        models = [
            Dobson85(
                clay=self.clay, sand=self.sand, mv=self.mv,
                freq=self.freq, bulk=self.bulk
            ),
            Hallikainen85(
                clay=self.clay, sand=self.sand, mv=self.mv,
                freq=self.freq, bulk=self.bulk
            ),
            Mironov2013(
                clay=self.clay, sand=self.sand, mv=self.mv,
                freq=self.freq, bulk=self.bulk
            ),
        ]
        
        for model in models:
            # Real part should be between dry and water permittivity
            self.assertGreater(np.real(model.eps), 3.0)
            self.assertLess(np.real(model.eps), 80.0)
            # Imaginary part should be positive (loss)
            self.assertGreaterEqual(np.imag(model.eps), 0.0)

    def test_models_monotonic_with_moisture(self):
        """Test that permittivity increases monotonically with moisture."""
        mv_values = [0.1, 0.3, 0.5, 0.7]
        
        for ModelClass in [Dobson85, Hallikainen85, Mironov2013]:
            eps_list = []
            for mv in mv_values:
                model = ModelClass(
                    clay=self.clay, sand=self.sand, mv=mv,
                    freq=self.freq, bulk=self.bulk
                )
                eps_list.append(np.real(model.eps))
            
            # Real permittivity should increase with moisture
            for i in range(len(eps_list) - 1):
                self.assertLess(eps_list[i], eps_list[i + 1],
                    msg=f"{ModelClass.__name__} failed monotonicity test")


if __name__ == '__main__':
    unittest.main()
