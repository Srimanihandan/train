import styles from "./Hero.module.css";

export default function Hero() {
  return (
    <section className={styles.hero}>
      <div className={styles.glow} aria-hidden="true" />
      <div className={styles.content}>
        <div className={styles.badge}>
          <span className={styles.badgeDot} />
          Synthetic training data
        </div>
        <h1 className={styles.title}>
          Explore train delays<br />
          <span className={styles.titleAccent}>with a random forest</span>
        </h1>
        <p className={styles.subtitle}>
          Change the departure time, distance and previous delay to see how a model responds. The demo uses simulated journeys.
        </p>
        <a href="#predictor" className={styles.cta}>
          Try the Predictor
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
            <path d="M3 8h10M9 4l4 4-4 4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </a>
      </div>
      <div className={styles.stats}>
        <div className={styles.stat}>
          <span className={styles.statValue}>4</span>
          <span className={styles.statLabel}>Journey inputs</span>
        </div>
        <div className={styles.statDivider} />
        <div className={styles.stat}>
          <span className={styles.statValue}>6</span>
          <span className={styles.statLabel}>Model features</span>
        </div>
        <div className={styles.statDivider} />
        <div className={styles.stat}>
          <span className={styles.statValue}>5,000</span>
          <span className={styles.statLabel}>Synthetic journeys</span>
        </div>
      </div>
    </section>
  );
}
