// UYM-009 ch08: pure timing calculations, not a hardware driver.
pub fn spi_setup_margin_ns(hz:f64, clock_path:f64, data_path:f64,
    co:f64, setup:f64, uncertainty:f64)->Option<f64>{
    if !hz.is_finite() || hz<=0.0 || [clock_path,data_path,co,setup,uncertainty]
        .iter().any(|x| !x.is_finite() || *x<0.0) {return None}
    Some(5e8/hz-clock_path-data_path-co-setup-uncertainty)
}
#[test]
fn margin(){assert_eq!(spi_setup_margin_ns(8e6,4.0,4.0,35.0,10.0,5.0),Some(4.5));}
