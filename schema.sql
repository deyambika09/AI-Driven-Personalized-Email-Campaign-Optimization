CREATE DATABASE IF NOT EXISTS email_campaign_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE email_campaign_db;

CREATE TABLE IF NOT EXISTS customers (
  customer_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(150) NOT NULL UNIQUE,
  interests VARCHAR(255) NOT NULL,
  purchase_history VARCHAR(255) DEFAULT '',
  preferred_hour TINYINT NOT NULL DEFAULT 10,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS campaigns (
  campaign_id INT AUTO_INCREMENT PRIMARY KEY,
  campaign_name VARCHAR(150) NOT NULL,
  subject_line VARCHAR(255) NOT NULL,
  email_content TEXT,
  variant VARCHAR(10) NOT NULL DEFAULT 'A',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS email_logs (
  log_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  customer_id INT NOT NULL,
  campaign_id INT NOT NULL,
  personalized_subject VARCHAR(255) NOT NULL,
  recommended_product VARCHAR(150),
  scheduled_hour TINYINT,
  status VARCHAR(30) NOT NULL DEFAULT 'prepared',
  opened TINYINT(1) NOT NULL DEFAULT 0,
  clicked TINYINT(1) NOT NULL DEFAULT 0,
  converted TINYINT(1) NOT NULL DEFAULT 0,
  sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
  FOREIGN KEY (campaign_id) REFERENCES campaigns(campaign_id) ON DELETE CASCADE,
  INDEX idx_campaign_variant (campaign_id)
);
