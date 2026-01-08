// src/components/IowaSpecificCrops.jsx
import React, { useState, useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import "../styles/IowaSpecificCrops.css";

export default function IowaSpecificCrops() {
  const [activeCategory, setActiveCategory] = useState("all");
  const [searchQuery, setSearchQuery] = useState("");
  const [filteredCrops, setFilteredCrops] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const heroRef = useRef(null);

  const crops = [
    {
      id: "apple",
      name: "Apple",
      icon: "🍎",
      description:
        "Detect diseases in apple trees with our specialized model trained on Iowa orchards.",
      path: "/apple-disease",
      available: true,
      category: "fruit",
      details: {
        varieties: ["Honeycrisp", "Red Delicious", "Golden Delicious", "Jonathan"],
        counties: ["Linn", "Johnson", "Story", "Polk"],
        seasons: ["Late Summer", "Fall"],
        prevalentDiseases: ["Apple Scab", "Fire Blight", "Cedar Apple Rust"],
      },
    },
    {
      id: "soybean",
      name: "Soybean",
      icon: "🌱",
      description:
        "Monitor and detect diseases in soybean crops - Iowa's second most important crop.",
      path: "/soybean-disease",
      available: true,
      category: "legume",
      featured: true,
      details: {
        varieties: ["Pioneer", "Asgrow", "NK", "Channel"],
        counties: ["Sioux", "Plymouth", "Pottawattamie", "Webster"],
        seasons: ["Spring", "Summer", "Fall"],
        prevalentDiseases: ["Sudden Death Syndrome", "White Mold", "Soybean Rust"],
      },
    },
    {
      id: "corn",
      name: "Corn",
      icon: "🌽",
      description:
        "Detect diseases in corn plants - Iowa's most important crop with advanced detection.",
      path: "/iowa-crops/corn",
      available: true,
      category: "grain",
      featured: true,
      details: {
        varieties: ["Pioneer", "DeKalb", "Channel", "Mycogen"],
        counties: ["Kossuth", "Pottawattamie", "Sioux", "Plymouth"],
        seasons: ["Spring", "Summer", "Fall"],
        prevalentDiseases: ["Northern Corn Leaf Blight", "Gray Leaf Spot", "Common Rust"],
      },
    },
    {
      id: "tomato",
      name: "Tomato",
      icon: "🍅",
      description: "Identify diseases affecting tomato plants in Iowa gardens and greenhouses.",
      path: "/iowa-crops/tomato",
      available: true,
      category: "vegetable",
      details: {
        varieties: ["Beefsteak", "Cherry", "Roma", "Early Girl"],
        counties: ["Johnson", "Linn", "Scott", "Black Hawk"],
        seasons: ["Summer", "Fall"],
        prevalentDiseases: ["Early Blight", "Late Blight", "Septoria Leaf Spot"],
      },
    },
    {
      id: "cassava",
      name: "Cassava",
      icon: "🥔",
      description: "Detect diseases in cassava crops grown in Iowa research facilities.",
      path: "/iowa-crops/cassava",
      available: true,
      category: "root",
      details: {
        varieties: ["TME 419", "TMS 98/0505", "TMS 30572", "NR 8082"],
        counties: ["Story", "Johnson", "Linn"],
        seasons: ["Summer"],
        prevalentDiseases: ["Cassava Mosaic", "Brown Streak", "Bacterial Blight"],
      },
    },
    {
      id: "wheat",
      name: "Wheat",
      icon: "🌾",
      description: "Monitor wheat health and detect diseases in Iowa wheat production.",
      path: "/iowa-crops/wheat",
      available: false,
      category: "grain",
      details: {
        varieties: ["Hard Red Winter", "Soft Red Winter", "Hard Red Spring"],
        counties: ["Kossuth", "Sioux", "Plymouth"],
        seasons: ["Spring", "Summer"],
        prevalentDiseases: ["Fusarium Head Blight", "Powdery Mildew", "Stripe Rust"],
      },
    },
    {
      id: "alfalfa",
      name: "Alfalfa",
      icon: "🌿",
      description: "Detect diseases in alfalfa, vital forage for Iowa's dairy and livestock.",
      path: "/iowa-crops/alfalfa",
      available: false,
      category: "forage",
      details: {
        varieties: ["Vernal", "Viking", "Ranger", "Buffalo"],
        counties: ["Allamakee", "Clayton", "Dubuque", "Winneshiek"],
        seasons: ["Spring", "Summer", "Fall"],
        prevalentDiseases: ["Phytophthora Root Rot", "Verticillium Wilt", "Anthracnose"],
      },
    },
  ];

  const categories = [
    { id: "all", name: "All Crops", icon: "🌾" },
    { id: "grain", name: "Grains", icon: "🌽" },
    { id: "vegetable", name: "Vegetables", icon: "🍅" },
    { id: "fruit", name: "Fruits", icon: "🍎" },
    { id: "legume", name: "Legumes", icon: "🌱" },
    { id: "root", name: "Root Crops", icon: "🥔" },
    { id: "forage", name: "Forage", icon: "🌿" },
  ];

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { staggerChildren: 0.1 } },
  };
  const itemVariants = {
    hidden: { y: 20, opacity: 0 },
    visible: { y: 0, opacity: 1, transition: { type: "spring", stiffness: 120 } },
  };

  useEffect(() => {
    const t = setTimeout(() => setIsLoading(false), 1200);
    return () => clearTimeout(t);
  }, []);

  useEffect(() => {
    const list = crops
      .filter((c) => activeCategory === "all" || c.category === activeCategory)
      .filter(
        (c) =>
          c.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
          c.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
          [...c.details.varieties, ...c.details.prevalentDiseases].some((item) =>
            item.toLowerCase().includes(searchQuery.toLowerCase())
          )
      );
    setFilteredCrops(list);
  }, [activeCategory, searchQuery]);

  useEffect(() => {
    const onScroll = () => {
      if (heroRef.current) {
        heroRef.current.style.backgroundPositionY = `${window.scrollY * 0.4}px`;
      }
    };
    window.addEventListener("scroll", onScroll);
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <div className="iowa-crops-container">
      <div className="iowa-crops-hero-section" ref={heroRef}>
        <div className="iowa-crops-hero-overlay" />
        <div className="iowa-crops-hero-content">
          <motion.h1 initial={{ opacity: 0, y: -30 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 1 }}>
            Iowa Specific Crops
          </motion.h1>
          <motion.p initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 1, delay: 0.3 }}>
            Specialized disease detection for Iowa&#39;s most important crops
          </motion.p>
        </div>
      </div>

      <div className="iowa-crops-content-wrapper">
        <div className="iowa-crops-search-filter-section">
          <div className="iowa-crops-search-bar">
            <input
              type="text"
              placeholder="Search crops by name, disease, or variety..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="iowa-crops-search-input"
            />
            <span className="iowa-crops-search-icon">🔍</span>
          </div>
          <div className="iowa-crops-category-filter">
            {categories.map((cat) => (
              <motion.button
                key={cat.id}
                className={`iowa-crops-category-btn ${activeCategory === cat.id ? "active" : ""}`}
                onClick={() => setActiveCategory(cat.id)}
                whileHover={{ scale: 1.05 }}
                transition={{ type: "spring", stiffness: 200 }}
              >
                <span className="iowa-crops-category-icon">{cat.icon}</span>
                {cat.name}
              </motion.button>
            ))}
          </div>
        </div>

        {isLoading && (
          <div className="iowa-crops-loading-container">
            <div className="iowa-crops-loader" />
            <p>Loading Iowa crops...</p>
          </div>
        )}

        {!isLoading && filteredCrops.length > 0 && (
          <motion.div className="iowa-crops-grid" variants={containerVariants} initial="hidden" animate="visible">
            {filteredCrops.map((crop) => (
              <motion.div
                key={crop.id}
                className={`iowa-crops-card ${!crop.available ? "coming-soon" : ""} ${
                  crop.featured ? "featured" : ""
                }`}
                variants={itemVariants}
                whileHover={{ translateY: -10 }}
              >
                <Link to={crop.path} className="iowa-crops-card-inner">
                  <div className="iowa-crops-icon-container">
                    <span className="iowa-crops-icon">{crop.icon}</span>
                  </div>
                  <div className="iowa-crops-content">
                    <h3>{crop.name}</h3>
                    <p className="iowa-crops-description">{crop.description}</p>
                    <div className="iowa-crops-detail-item">
                      <span className="iowa-crops-detail-label">Varieties:</span>
                      <div className="iowa-crops-detail-tags">
                        {crop.details.varieties.slice(0, 2).map((v, i) => (
                          <span key={i} className="iowa-crops-tag">
                            {v}
                          </span>
                        ))}
                        {crop.details.varieties.length > 2 && (
                          <span className="iowa-crops-tag-more">
                            +{crop.details.varieties.length - 2}
                          </span>
                        )}
                      </div>
                    </div>
                    <div className="iowa-crops-detail-item">
                      <span className="iowa-crops-detail-label">Diseases:</span>
                      <div className="iowa-crops-detail-tags">
                        {crop.details.prevalentDiseases.slice(0, 2).map((d, i) => (
                          <span key={i} className="iowa-crops-tag-disease">
                            {d}
                          </span>
                        ))}
                        {crop.details.prevalentDiseases.length > 2 && (
                          <span className="iowa-crops-tag-more">
                            +{crop.details.prevalentDiseases.length - 2}
                          </span>
                        )}
                      </div>
                    </div>
                    <div className="iowa-crops-action">
                      <span className="iowa-crops-action-btn">
                        {crop.available ? "Analyze Now" : "Coming Soon"}
                      </span>
                    </div>
                  </div>
                  {crop.featured && <div className="iowa-crops-featured-badge">Featured</div>}
                  {!crop.available && <div className="iowa-crops-coming-soon-badge">Coming Soon</div>}
                </Link>
              </motion.div>
            ))}
          </motion.div>
        )}

        {!isLoading && filteredCrops.length === 0 && (
          <div className="iowa-crops-no-results">
            <div className="iowa-crops-no-results-icon">🌾</div>
            <h3>No matching crops found</h3>
            <p>Try adjusting your search or filters.</p>
            <button
              className="iowa-crops-reset-btn"
              onClick={() => {
                setSearchQuery("");
                setActiveCategory("all");
              }}
            >
              Reset Filters
            </button>
          </div>
        )}

        <motion.div
          className="iowa-crops-info-section"
          initial={{ opacity: 0, y: 40 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
        >
          <motion.div
            className="iowa-crops-info-columns"
            initial="hidden"
            whileInView="visible"
            variants={{ hidden: {}, visible: { transition: { staggerChildren: 0.2 } } }}
          >
            <motion.div
              className="iowa-crops-info-column"
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
            >
              <h2>Iowa Agriculture</h2>
              <p>Iowa is a leading agricultural state, producing a significant share of the nation's corn, soybeans, and more. Our models are trained on local data for pinpoint accuracy.</p>
              <p>Unique soil, climate, and growing cycles in Iowa present specific challenges. Our AI solutions meet those challenges head-on.</p>
            </motion.div>
            <motion.div
              className="iowa-crops-info-column stats"
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.2 }}
            >
              <div className="iowa-crops-stat-item">
                <div className="iowa-crops-stat-number">92%</div>
                <div className="iowa-crops-stat-label">Detection Accuracy</div>
              </div>
              <div className="iowa-crops-stat-item">
                <div className="iowa-crops-stat-number">30+</div>
                <div className="iowa-crops-stat-label">Iowa-specific Patterns</div>
              </div>
              <div className="iowa-crops-stat-item">
                <div className="iowa-crops-stat-number">100+</div>
                <div className="iowa-crops-stat-label">Farms Served</div>
              </div>
            </motion.div>
          </motion.div>
          <motion.div
            className="iowa-crops-cta-container"
            initial={{ opacity: 0, scale: 0.8 }}
            whileInView={{ opacity: 1, scale: 1 }}
            transition={{ type: "spring", stiffness: 80, damping: 12 }}
            viewport={{ once: true }}
          >
            <Link to="/iowa-resources" className="iowa-crops-info-cta">Iowa Resources</Link>
            <Link to="/" className="iowa-crops-back-button">← Back</Link>
          </motion.div>
        </motion.div>
      </div>
    </div>
  );
}