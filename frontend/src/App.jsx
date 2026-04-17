import { BrowserRouter as Router, Route, Routes } from "react-router-dom";

import Navbar from "./components/Navbar";
import "./App.css";
import AiStyle from "./pages/AiStyle";
import Home from "./pages/Home";
import Profile from "./pages/Profile";
import ProductDetail from "./pages/ProductDetail";
import QuickStore from "./pages/QuickStore";
import Store from "./pages/Store";
import Wardrobe from "./pages/Wardrobe";
import WeatherStore from "./pages/WeatherStore";

function App() {
  return (
    <Router>
      <div className="app-shell">
        <Navbar />
        <main className="main-content" role="main">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/store" element={<Store />} />
            <Route path="/quick-store" element={<QuickStore />} />
            <Route path="/weather-store" element={<WeatherStore />} />
            <Route path="/wardrobe" element={<Wardrobe />} />
            <Route path="/ai-style" element={<AiStyle />} />
            <Route path="/products/:productId" element={<ProductDetail />} />
            <Route path="/profile" element={<Profile />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
