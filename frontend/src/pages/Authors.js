import React from "react";
import "../styles/Authors.css";

// Dynamic import (to prevent broken images)
const authors = [
  { name: "Abhay", image: require("../assets/authors/abhay.jpg") },
  { name: "Srika", image: require("../assets/authors/srika.jpg") },
  { name: "Neha", image: require("../assets/authors/neha.jpg") },
  { name: "Umesh", image: require("../assets/authors/umesh.jpg") },
  { name: "Syam",image: require("../assets/authors/syam.jpg") }
];

const Authors = () => {
  return (
    <div className="authors-container">
      <h2>Meet Our Team</h2>
      <div className="authors-list">
        {authors.map((author, index) => (
          <div key={index} className="author-card">
            <img src={author.image} alt={author.name} className="author-image" />
            <h3>{author.name}</h3>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Authors;