use std::{cmp::Reverse, env, process};

// Создать вектор исходных чисел из произвольного числа выражений.
macro_rules! sample {
    ($($value:expr),* $(,)?) => { vec![$($value),*] };
}

fn sort_by_magnitude(data: &mut [i64]) {
    // Стабильная сортировка сохраняет порядок при одинаковых модулях.
    data.sort_by_key(|x| Reverse(x.unsigned_abs()));
}

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();
    let mut data = if args.is_empty() {
        sample![4, -30, 30, 100, -100, 123, 1, 0, -1, -4]
    } else {
        args.iter().map(|s| s.parse::<i64>().unwrap_or_else(|_| {
            eprintln!("Ожидалось целое число i64: {s}");
            process::exit(2);
        })).collect()
    };
    println!("До сортировки: {data:?}");
    sort_by_magnitude(&mut data);
    println!("По убыванию модуля: {data:?}");
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn mixed_signs() {
        let mut data = sample![2, -9, 0, 5];
        sort_by_magnitude(&mut data);
        assert_eq!(data, [-9, 5, 2, 0]);
    }

    #[test]
    fn stable_ties() {
        let mut data = sample![-2, 3, 2, -3, -2];
        sort_by_magnitude(&mut data);
        assert_eq!(data, [3, -3, -2, 2, -2]);
    }

    #[test]
    fn minimum_integer() {
        let mut data = sample![i64::MAX, i64::MIN];
        sort_by_magnitude(&mut data);
        assert_eq!(data, [i64::MIN, i64::MAX]);
    }

    #[test]
    fn empty_input() {
        let mut data: Vec<i64> = sample![];
        sort_by_magnitude(&mut data);
        assert!(data.is_empty());
    }
}
