//! The AI data of an addon's own cars at an added track.
//!
//! A season addon ships AI data for its cars at stock tracks only. Its `vp_times` (the time to every 5 m of the
//! lap, for each grip, mass and engine setting) belong to one track; its acceleration, braking, cornering,
//! cruising and throttle tables belong to the car. At an added track a car takes its own tables from a stock track
//! its addon ships, and the track's stock `vp_times` at the pace the car has against the stock car of the same
//! speed at those tracks.
//!
//! A stock track's `vp_times` step every 5 m; an added track's may step further (a long lap has about as many
//! steps as a stock one), so its own lap length sets its speeds.

use std::path::PathBuf;

use swofty_formats::erp::{Erp, Resource};

use crate::{Error, Result};

/// The tables of a car's AI data that name no track.
pub const CAR_TABLES: [&str; 5] = ["acpd", "brpd", "copd", "crpd", "thpd"];
pub const TIMES: &str = "vp_times";
/// How many of the stock tracks an addon ships data for are read for one car.
pub const MAX_TRACKS: usize = 8;

const STEP_METRES: f64 = 5.0;
const HEAD_WORDS: usize = 3;
const BLOCK_WORDS: usize = 9;
const BLOCK_COUNT: usize = 8;
const SPEED_BIN: f64 = 3.0;
const SPEED_BINS: usize = 48;
/// Fewer steps than this in a speed bin say nothing about the car.
const MIN_STEPS: usize = 20;
const PACE_RANGE: std::ops::RangeInclusive<f64> = 0.5..=4.0;

/// The AI data an addon ships for one of its teams at a stock track, and the track's stock data beside it.
#[derive(Debug, Clone, PartialEq, Eq, PartialOrd, Ord)]
pub struct OwnTrack {
    pub code: String,
    pub own: PathBuf,
    pub stock: PathBuf,
}

/// Every `n`th of `tracks`, so at most [`MAX_TRACKS`] are left.
pub fn some_of(tracks: Vec<OwnTrack>) -> Vec<OwnTrack> {
    let count = tracks.len();
    if count <= MAX_TRACKS {
        return tracks;
    }
    let picked: Vec<usize> = (0..MAX_TRACKS).map(|i| i * count / MAX_TRACKS).collect();
    tracks
        .into_iter()
        .enumerate()
        .filter_map(|(i, t)| picked.contains(&i).then_some(t))
        .collect()
}

fn bad(what: &str) -> Error {
    Error::Other(format!("vp_times: {what}"))
}

/// Where one block's cumulative times stand in a `vp_times` file, in words.
type Span = std::ops::Range<usize>;

struct Times {
    words: Vec<u32>,
    /// The word that holds each table's vehicle hash.
    vehicles: Vec<usize>,
    /// Each table's blocks: the lap's, then the pit lane's.
    tables: Vec<Vec<Span>>,
}

impl Times {
    fn parse(data: &[u8]) -> Result<Self> {
        if !data.len().is_multiple_of(4) {
            return Err(bad("the size is not a whole number of words"));
        }
        let words: Vec<u32> = data
            .chunks_exact(4)
            .map(|b| u32::from_le_bytes(b.try_into().expect("4 bytes")))
            .collect();
        let (mut vehicles, mut tables) = (Vec::new(), Vec::new());
        let mut at = 0;
        while at < words.len() {
            let blocks = *words.get(at + 2).ok_or_else(|| bad("a table is cut short"))?;
            vehicles.push(at + 1);
            at += HEAD_WORDS;
            let mut spans = Vec::new();
            for _ in 0..blocks {
                let count = *words
                    .get(at + BLOCK_COUNT - 1)
                    .ok_or_else(|| bad("a block is cut short"))? as usize;
                let start = at + BLOCK_WORDS;
                let end = count
                    .checked_sub(1)
                    .and_then(|n| start.checked_add(n))
                    .filter(|end| *end <= words.len())
                    .ok_or_else(|| bad("a block is cut short"))?;
                spans.push(start..end);
                at = end;
            }
            tables.push(spans);
        }
        if tables.first().is_none_or(Vec::is_empty) {
            return Err(bad("there is no lap"));
        }
        Ok(Self {
            words,
            vehicles,
            tables,
        })
    }

    /// The seconds each step of the first lap block takes.
    fn lap_steps(&self) -> Result<Vec<f64>> {
        let steps = self.steps(&self.tables[0][0]);
        match steps.is_empty() || steps.iter().any(|s| !s.is_finite() || *s <= 0.0) {
            true => Err(bad("the lap's times do not rise")),
            false => Ok(steps),
        }
    }

    fn steps(&self, span: &Span) -> Vec<f64> {
        let mut last = 0.0;
        self.words[span.clone()]
            .iter()
            .map(|w| {
                let t = f64::from(f32::from_bits(*w));
                let step = t - last;
                last = t;
                step
            })
            .collect()
    }
}

/// How much longer than the stock car a car takes over a step, by the stock car's speed there.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct Pace(Vec<(f64, f64)>);

impl Pace {
    fn at(&self, speed: f64) -> f64 {
        let after = self.0.partition_point(|(v, _)| *v < speed);
        match (
            after.checked_sub(1).and_then(|i| self.0.get(i)),
            self.0.get(after),
        ) {
            (Some((v0, p0)), Some((v1, p1))) => p0 + (p1 - p0) * (speed - v0) / (v1 - v0),
            (Some((_, p)), None) | (None, Some((_, p))) => *p,
            (None, None) => 1.0,
        }
    }
}

/// A car's pace against the stock car's, from `(own, stock)` lap steps of the same tracks.
fn pace(laps: &[(Vec<f64>, Vec<f64>)]) -> Result<Pace> {
    let mut bins = vec![(0.0, 0.0, 0.0, 0usize); SPEED_BINS];
    for (own, stock) in laps {
        for (o, s) in own.iter().zip(stock) {
            let speed = STEP_METRES / s;
            let bin = &mut bins[((speed / SPEED_BIN) as usize).min(SPEED_BINS - 1)];
            *bin = (bin.0 + o, bin.1 + s, bin.2 + speed, bin.3 + 1);
        }
    }
    let points: Vec<(f64, f64)> = bins
        .into_iter()
        .filter(|b| b.3 >= MIN_STEPS)
        .map(|(own, stock, speed, count)| (speed / count as f64, own / stock))
        .collect();
    if points.is_empty() {
        return Err(bad("the stock tracks give no pace"));
    }
    match points.iter().all(|(_, p)| PACE_RANGE.contains(p)) {
        true => Ok(Pace(points)),
        false => Err(bad("the addon's times are out of range")),
    }
}

/// The track's stock `vp_times` at a car's pace. Each step takes the pace of the first lap block's speed there (a
/// step is `step` metres), so the blocks of every grip, mass and engine setting keep their ratios. The pit lane's
/// times stay: every car drives it at the limiter. `vehicles` are the vehicle hashes the addon's own file has.
fn paced(mut times: Times, pace: &Pace, vehicles: &[u32], step: f64) -> Result<Vec<u8>> {
    let factors: Vec<f64> = times.lap_steps()?.iter().map(|s| pace.at(step / s)).collect();
    for span in times.tables[0].clone() {
        let steps = times.steps(&span);
        let count = steps.len();
        let mut total = 0.0;
        for (i, (word, step)) in times.words[span].iter_mut().zip(steps).enumerate() {
            total += step * factors[i * factors.len() / count];
            *word = (total as f32).to_bits();
        }
    }
    for (at, vehicle) in times.vehicles.iter().zip(vehicles) {
        times.words[*at] = *vehicle;
    }
    Ok(times.words.iter().flat_map(|w| w.to_le_bytes()).collect())
}

/// What an addon's data for one team at stock tracks gives an added track.
pub struct OwnData {
    /// The car's own tables, from the stock track of `from`.
    pub tables: Vec<Resource>,
    pub times: Vec<u8>,
    /// The stock track the tables come from: the one the stock car laps at the nearest average speed.
    pub from: String,
    /// How many stock tracks the pace comes from.
    pub tracks: usize,
}

/// The metres of one step of a lap of `steps` steps: a stock track's 5 m, or the share of the lap's `metres`.
fn step_metres(steps: usize, metres: Option<f64>) -> f64 {
    match metres.filter(|m| m.is_finite() && *m > 0.0) {
        Some(m) if steps > 0 => m / steps as f64,
        _ => STEP_METRES,
    }
}

/// A team's data for a track whose stock `vp_times` are `stock_times` and whose lap is `lap_metres` long, from the
/// stock tracks `tracks`.
pub fn own_data(tracks: &[OwnTrack], stock_times: &[u8], lap_metres: Option<f64>) -> Result<OwnData> {
    let target = Times::parse(stock_times)?;
    let average = |steps: &[f64]| steps.len() as f64 * STEP_METRES / steps.iter().sum::<f64>();
    let target_steps = target.lap_steps()?;
    let step = step_metres(target_steps.len(), lap_metres);
    let speed = average(&target_steps) * step / STEP_METRES;
    let (mut laps, mut vehicles) = (Vec::new(), Vec::new());
    let mut nearest: Option<(f64, Vec<Resource>, &str)> = None;
    for track in tracks {
        let of = |path: &std::path::Path, exts: &[&str]| {
            Erp::read_matching(path, |n| extension(n).is_some_and(|e| exts.contains(&e)))
        };
        let Ok(stock) = of(&track.stock, &[TIMES]) else {
            continue;
        };
        let mut own = of(&track.own, &[&CAR_TABLES[..], &[TIMES]].concat())?;
        let Some(at) = own.iter().position(|r| extension(&r.name) == Some(TIMES)) else {
            continue;
        };
        let own_times = Times::parse(&own.swap_remove(at).fragments[0].data()?)?;
        let Some(stock) = stock.first() else {
            continue;
        };
        let stock = Times::parse(&stock.fragments[0].data()?)?;
        let (own_steps, stock_steps) = (own_times.lap_steps()?, stock.lap_steps()?);
        if own_steps.len() != stock_steps.len() || own.len() != CAR_TABLES.len() {
            continue;
        }
        let off = (average(&stock_steps) - speed).abs();
        if nearest.as_ref().is_none_or(|(best, ..)| off < *best) {
            vehicles = own_times.vehicles.iter().map(|at| own_times.words[*at]).collect();
            nearest = Some((off, own, &track.code));
        }
        laps.push((own_steps, stock_steps));
    }
    let Some((_, tables, from)) = nearest else {
        return Err(bad("the addon has no data to compare with a stock track's"));
    };
    Ok(OwnData {
        tables,
        times: paced(target, &pace(&laps)?, &vehicles, step)?,
        from: from.to_owned(),
        tracks: laps.len(),
    })
}

/// The extension of a resource name, without its query.
pub fn extension(name: &str) -> Option<&str> {
    Some(name.split('?').next()?.rsplit_once('.')?.1)
}

#[cfg(test)]
pub(crate) mod tests {
    use super::*;

    /// A `vp_times` file of two lap blocks, the second 10 % slower, and one pit lane block, for a lap with a step
    /// of each of `speeds` (m/s).
    pub(crate) fn times_file(vehicle: u32, speeds: &[f64]) -> Vec<u8> {
        let mut words: Vec<u32> = Vec::new();
        for blocks in [&[1.0, 1.1][..], &[3.0]] {
            words.extend([3, vehicle, blocks.len() as u32]);
            for factor in blocks {
                words.extend([
                    0,
                    1f32.to_bits(),
                    1f32.to_bits(),
                    0,
                    0,
                    798f32.to_bits(),
                    1f32.to_bits(),
                ]);
                words.extend([speeds.len() as u32 + 1, 0]);
                let mut t = 0.0;
                words.extend(speeds.iter().map(|v| {
                    t += factor * STEP_METRES / v;
                    (t as f32).to_bits()
                }));
            }
        }
        words.iter().flat_map(|w| w.to_le_bytes()).collect()
    }

    pub(crate) fn lap(low: f64, high: f64) -> Vec<f64> {
        (0..400)
            .map(|i| low + (high - low) * f64::from(i % 100) / 100.0)
            .collect()
    }

    fn seconds(data: &[u8], table: usize, block: usize) -> f64 {
        let times = Times::parse(data).unwrap();
        times.steps(&times.tables[table][block]).iter().sum()
    }

    #[test]
    fn a_slower_cars_times_keep_the_ratios_of_the_blocks_and_the_pit_lane() {
        let steps = |data: &[u8]| Times::parse(data).unwrap().lap_steps().unwrap();
        // The car is half as fast everywhere.
        let stock = lap(20.0, 80.0);
        let own: Vec<f64> = stock.iter().map(|v| v / 2.0).collect();
        let pace = pace(&[(steps(&times_file(7, &own)), steps(&times_file(9, &stock)))]).unwrap();
        let track = times_file(9, &lap(15.0, 90.0));
        let out = paced(Times::parse(&track).unwrap(), &pace, &[7, 7], STEP_METRES).unwrap();
        assert_eq!(out.len(), track.len());
        let near = |a: f64, b: f64| assert!((a / b - 1.0).abs() < 1e-3, "{a} {b}");
        near(seconds(&out, 0, 0), 2.0 * seconds(&track, 0, 0));
        near(seconds(&out, 0, 1), 1.1 * seconds(&out, 0, 0));
        near(seconds(&out, 1, 0), seconds(&track, 1, 0));
        let times = Times::parse(&out).unwrap();
        assert!(times.vehicles.iter().all(|at| times.words[*at] == 7));
    }

    #[test]
    fn pace_follows_the_speed_of_the_track() {
        let pace = Pace(vec![(20.0, 1.2), (60.0, 1.6)]);
        assert_eq!(pace.at(10.0), 1.2);
        assert!((pace.at(40.0) - 1.4).abs() < 1e-9);
        assert_eq!(pace.at(90.0), 1.6);
    }

    #[test]
    fn a_long_track_with_longer_steps_takes_the_pace_of_its_true_speeds() {
        let steps = |data: &[u8]| Times::parse(data).unwrap().lap_steps().unwrap();
        // The car is as fast as the stock car up to 50 m/s and half as fast above.
        let stock: Vec<f64> = (0..400).map(|i| [30.0, 80.0][i % 2]).collect();
        let own: Vec<f64> = stock
            .iter()
            .map(|v| if *v > 50.0 { v / 2.0 } else { *v })
            .collect();
        let pace = pace(&[(steps(&times_file(7, &own)), steps(&times_file(9, &stock)))]).unwrap();
        // A lap of 400 steps of 20 m at 80 m/s: with 5 m steps its speeds would read as 20 m/s.
        let fast = times_file(9, &[20.0; 400]);
        let lap_of = |out: &[u8]| seconds(out, 0, 0);
        let at = |metres: Option<f64>| {
            let step = step_metres(400, metres);
            lap_of(&paced(Times::parse(&fast).unwrap(), &pace, &[7, 7], step).unwrap())
        };
        assert!(
            (at(None) / lap_of(&fast) - 1.0).abs() < 1e-3,
            "5 m steps: slow, so no loss"
        );
        assert!(
            (at(Some(8000.0)) / lap_of(&fast) - 2.0).abs() < 1e-3,
            "20 m steps: fast, twice the time"
        );
        assert_eq!(step_metres(400, Some(0.0)), STEP_METRES);
        assert_eq!(step_metres(0, Some(8000.0)), STEP_METRES);
    }

    #[test]
    fn a_damaged_file_is_refused() {
        let good = times_file(1, &lap(20.0, 80.0));
        assert!(Times::parse(&good).is_ok());
        for cut in [good.len() - 4, good.len() - 3, 8, 0] {
            assert!(Times::parse(&good[..cut]).is_err(), "{cut}");
        }
        let mut count = good;
        count[(HEAD_WORDS + BLOCK_COUNT - 1) * 4..][..4].copy_from_slice(&0u32.to_le_bytes());
        assert!(Times::parse(&count).is_err());
    }

    #[test]
    fn tracks_are_picked_across_the_list() {
        let tracks: Vec<OwnTrack> = (0..28)
            .map(|i| OwnTrack {
                code: format!("{i:02}"),
                own: PathBuf::new(),
                stock: PathBuf::new(),
            })
            .collect();
        let picked = some_of(tracks.clone());
        assert_eq!(picked.len(), MAX_TRACKS);
        assert_eq!((picked[0].code.as_str(), picked[7].code.as_str()), ("00", "24"));
        assert_eq!(some_of(tracks[..6].to_vec()).len(), 6);
    }
}
