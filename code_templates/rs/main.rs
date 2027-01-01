use std::io::{self, Write};

fn main() {
    let mut out = io::BufWriter::new(io::stdout().lock());

    // TODO: پیاده‌سازی راه‌حل

    out.flush().unwrap();
}
