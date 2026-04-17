import { Bot, CloudSun, House, Shirt, ShoppingBag, UserCircle2, Zap } from "lucide-react";
import { NavLink } from "react-router-dom";

const navItems = [
  { to: "/store", label: "Store", icon: ShoppingBag },
  { to: "/quick-store", label: "Quick Store", icon: Zap },
  { to: "/weather-store", label: "Weather Store", icon: CloudSun },
  { to: "/wardrobe", label: "Wardrobe", icon: Shirt },
  { to: "/ai-style", label: "AI Style", icon: Bot },
  { to: "/profile", label: "Profile", icon: UserCircle2, profileOnly: true },
];

function Navbar() {
  return (
    <header className="navbar">
      <NavLink to="/" className="brand-mark">
        <House size={18} />
        <span>FashionAI</span>
      </NavLink>

      <nav className="nav-links" aria-label="Main">
        {navItems
          .filter((item) => !item.profileOnly)
          .map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to} className="nav-link">
              <Icon size={16} />
              <span>{label}</span>
            </NavLink>
          ))}
      </nav>

      <NavLink to="/profile" className="profile-icon" aria-label="Profile">
        <UserCircle2 size={24} />
      </NavLink>
    </header>
  );
}

export default Navbar;
