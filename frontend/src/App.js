import { useState, useEffect } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route, Link, useNavigate } from "react-router-dom";
import axios from "axios";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogFooter } from "@/components/ui/dialog";
import { toast } from "sonner";
import { ShoppingCart, Trash2, Plus, Minus, Package, CheckCircle } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ProductsPage = ({ cartCount, setCartCount }) => {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchProducts();
    fetchCartCount();
  }, []);

  const fetchProducts = async () => {
    try {
      const response = await axios.get(`${API}/products`);
      setProducts(response.data);
    } catch (error) {
      console.error("Error fetching products:", error);
      toast.error("Failed to load products");
    } finally {
      setLoading(false);
    }
  };

  const fetchCartCount = async () => {
    try {
      const response = await axios.get(`${API}/cart`);
      setCartCount(response.data.itemCount);
    } catch (error) {
      console.error("Error fetching cart count:", error);
    }
  };

  const addToCart = async (productId) => {
    try {
      await axios.post(`${API}/cart`, { productId, quantity: 1 });
      toast.success("Added to cart!");
      fetchCartCount();
    } catch (error) {
      console.error("Error adding to cart:", error);
      toast.error("Failed to add to cart");
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-16 w-16 border-t-2 border-b-2 border-primary"></div>
      </div>
    );
  }

  return (
    <div className="products-container">
      <div className="products-header">
        <div>
          <h1 className="products-title">Our Products</h1>
          <p className="products-subtitle">Discover amazing products at great prices</p>
        </div>
      </div>

      <div className="products-grid">
        {products.map((product) => (
          <Card key={product.id} className="product-card" data-testid={`product-card-${product.id}`}>
            <CardHeader className="p-0">
              <div className="product-image-wrapper">
                <img
                  src={product.image}
                  alt={product.name}
                  className="product-image"
                  data-testid={`product-image-${product.id}`}
                />
                <Badge className="product-badge" data-testid={`product-category-${product.id}`}>
                  {product.category}
                </Badge>
              </div>
            </CardHeader>
            <CardContent className="p-6">
              <CardTitle className="text-xl mb-2" data-testid={`product-name-${product.id}`}>
                {product.name}
              </CardTitle>
              <CardDescription className="text-sm mb-4" data-testid={`product-description-${product.id}`}>
                {product.description}
              </CardDescription>
              <div className="flex items-center justify-between">
                <span className="product-price" data-testid={`product-price-${product.id}`}>
                  ${product.price.toFixed(2)}
                </span>
                <Badge variant="outline" className="text-xs" data-testid={`product-stock-${product.id}`}>
                  {product.stock} in stock
                </Badge>
              </div>
            </CardContent>
            <CardFooter className="p-6 pt-0">
              <Button
                className="w-full add-to-cart-btn"
                onClick={() => addToCart(product.id)}
                data-testid={`add-to-cart-btn-${product.id}`}
              >
                <ShoppingCart className="mr-2 h-4 w-4" />
                Add to Cart
              </Button>
            </CardFooter>
          </Card>
        ))}
      </div>
    </div>
  );
};

const CartPage = ({ setCartCount }) => {
  const [cartData, setCartData] = useState({ items: [], total: 0, itemCount: 0 });
  const [loading, setLoading] = useState(true);
  const [showCheckout, setShowCheckout] = useState(false);
  const [checkoutForm, setCheckoutForm] = useState({ name: "", email: "" });
  const [receipt, setReceipt] = useState(null);
  const [showReceipt, setShowReceipt] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    fetchCart();
  }, []);

  const fetchCart = async () => {
    try {
      const response = await axios.get(`${API}/cart`);
      setCartData(response.data);
      setCartCount(response.data.itemCount);
    } catch (error) {
      console.error("Error fetching cart:", error);
      toast.error("Failed to load cart");
    } finally {
      setLoading(false);
    }
  };

  const updateQuantity = async (itemId, newQuantity) => {
    if (newQuantity < 1) return;
    try {
      await axios.put(`${API}/cart/${itemId}`, { quantity: newQuantity });
      fetchCart();
    } catch (error) {
      console.error("Error updating quantity:", error);
      toast.error("Failed to update quantity");
    }
  };

  const removeItem = async (itemId) => {
    try {
      await axios.delete(`${API}/cart/${itemId}`);
      toast.success("Item removed from cart");
      fetchCart();
    } catch (error) {
      console.error("Error removing item:", error);
      toast.error("Failed to remove item");
    }
  };

  const handleCheckout = async (e) => {
    e.preventDefault();
    try {
      const response = await axios.post(`${API}/checkout`, {
        name: checkoutForm.name,
        email: checkoutForm.email,
        cartItems: cartData.items
      });
      setReceipt(response.data);
      setShowCheckout(false);
      setShowReceipt(true);
      setCartCount(0);
      toast.success("Order placed successfully!");
    } catch (error) {
      console.error("Error during checkout:", error);
      toast.error("Checkout failed. Please try again.");
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-16 w-16 border-t-2 border-b-2 border-primary"></div>
      </div>
    );
  }

  if (cartData.items.length === 0) {
    return (
      <div className="empty-cart" data-testid="empty-cart">
        <Package className="empty-cart-icon" />
        <h2 className="empty-cart-title">Your cart is empty</h2>
        <p className="empty-cart-subtitle">Add some products to get started!</p>
        <Button onClick={() => navigate("/")} className="mt-6" data-testid="continue-shopping-btn">
          Continue Shopping
        </Button>
      </div>
    );
  }

  return (
    <>
      <div className="cart-container">
        <div className="cart-header">
          <h1 className="cart-title">Shopping Cart</h1>
          <p className="cart-subtitle">{cartData.itemCount} items in your cart</p>
        </div>

        <div className="cart-content">
          <div className="cart-items">
            {cartData.items.map((item) => (
              <Card key={item.id} className="cart-item-card" data-testid={`cart-item-${item.id}`}>
                <div className="cart-item-content">
                  <img
                    src={item.image}
                    alt={item.name}
                    className="cart-item-image"
                    data-testid={`cart-item-image-${item.id}`}
                  />
                  <div className="cart-item-details">
                    <h3 className="cart-item-name" data-testid={`cart-item-name-${item.id}`}>
                      {item.name}
                    </h3>
                    <p className="cart-item-description" data-testid={`cart-item-description-${item.id}`}>
                      {item.description}
                    </p>
                    <div className="cart-item-price" data-testid={`cart-item-price-${item.id}`}>
                      ${item.price.toFixed(2)}
                    </div>
                  </div>
                  <div className="cart-item-actions">
                    <div className="quantity-controls">
                      <Button
                        variant="outline"
                        size="icon"
                        onClick={() => updateQuantity(item.id, item.quantity - 1)}
                        disabled={item.quantity <= 1}
                        data-testid={`decrease-qty-btn-${item.id}`}
                      >
                        <Minus className="h-4 w-4" />
                      </Button>
                      <span className="quantity-display" data-testid={`cart-item-quantity-${item.id}`}>
                        {item.quantity}
                      </span>
                      <Button
                        variant="outline"
                        size="icon"
                        onClick={() => updateQuantity(item.id, item.quantity + 1)}
                        data-testid={`increase-qty-btn-${item.id}`}
                      >
                        <Plus className="h-4 w-4" />
                      </Button>
                    </div>
                    <Button
                      variant="destructive"
                      size="icon"
                      onClick={() => removeItem(item.id)}
                      className="mt-2"
                      data-testid={`remove-item-btn-${item.id}`}
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              </Card>
            ))}
          </div>

          <div className="cart-summary-wrapper">
            <Card className="cart-summary" data-testid="cart-summary">
              <CardHeader>
                <CardTitle>Order Summary</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="summary-row">
                  <span>Subtotal</span>
                  <span data-testid="cart-subtotal">${cartData.total.toFixed(2)}</span>
                </div>
                <div className="summary-row">
                  <span>Shipping</span>
                  <span className="text-green-600">Free</span>
                </div>
                <div className="summary-divider"></div>
                <div className="summary-row summary-total">
                  <span>Total</span>
                  <span data-testid="cart-total">${cartData.total.toFixed(2)}</span>
                </div>
              </CardContent>
              <CardFooter>
                <Button
                  className="w-full checkout-btn"
                  onClick={() => setShowCheckout(true)}
                  data-testid="checkout-btn"
                >
                  Proceed to Checkout
                </Button>
              </CardFooter>
            </Card>
          </div>
        </div>
      </div>

      {/* Checkout Dialog */}
      <Dialog open={showCheckout} onOpenChange={setShowCheckout}>
        <DialogContent data-testid="checkout-dialog">
          <DialogHeader>
            <DialogTitle>Checkout</DialogTitle>
            <DialogDescription>
              Enter your details to complete the order
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleCheckout}>
            <div className="space-y-4 py-4">
              <div>
                <Label htmlFor="name">Full Name</Label>
                <Input
                  id="name"
                  type="text"
                  placeholder="John Doe"
                  value={checkoutForm.name}
                  onChange={(e) => setCheckoutForm({ ...checkoutForm, name: e.target.value })}
                  required
                  data-testid="checkout-name-input"
                />
              </div>
              <div>
                <Label htmlFor="email">Email</Label>
                <Input
                  id="email"
                  type="email"
                  placeholder="john@example.com"
                  value={checkoutForm.email}
                  onChange={(e) => setCheckoutForm({ ...checkoutForm, email: e.target.value })}
                  required
                  data-testid="checkout-email-input"
                />
              </div>
            </div>
            <DialogFooter>
              <Button type="submit" className="w-full" data-testid="submit-checkout-btn">
                Complete Order
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Receipt Dialog */}
      <Dialog open={showReceipt} onOpenChange={setShowReceipt}>
        <DialogContent className="max-w-md" data-testid="receipt-dialog">
          <DialogHeader>
            <div className="flex justify-center mb-4">
              <div className="receipt-check-icon">
                <CheckCircle className="h-12 w-12" />
              </div>
            </div>
            <DialogTitle className="text-center text-2xl">Order Confirmed!</DialogTitle>
            <DialogDescription className="text-center">
              Thank you for your purchase
            </DialogDescription>
          </DialogHeader>
          {receipt && (
            <div className="receipt-details" data-testid="receipt-details">
              <div className="receipt-row">
                <span className="receipt-label">Order ID:</span>
                <span className="receipt-value" data-testid="receipt-order-id">{receipt.orderId}</span>
              </div>
              <div className="receipt-row">
                <span className="receipt-label">Customer:</span>
                <span className="receipt-value" data-testid="receipt-customer-name">{receipt.customerName}</span>
              </div>
              <div className="receipt-row">
                <span className="receipt-label">Email:</span>
                <span className="receipt-value" data-testid="receipt-customer-email">{receipt.customerEmail}</span>
              </div>
              <div className="receipt-divider"></div>
              <div className="receipt-items">
                {receipt.items.map((item, index) => (
                  <div key={index} className="receipt-item" data-testid={`receipt-item-${index}`}>
                    <span>{item.name} x{item.quantity}</span>
                    <span>${(item.price * item.quantity).toFixed(2)}</span>
                  </div>
                ))}
              </div>
              <div className="receipt-divider"></div>
              <div className="receipt-total">
                <span>Total Amount:</span>
                <span data-testid="receipt-total">${receipt.total.toFixed(2)}</span>
              </div>
            </div>
          )}
          <DialogFooter>
            <Button
              className="w-full"
              onClick={() => {
                setShowReceipt(false);
                navigate("/");
              }}
              data-testid="continue-shopping-receipt-btn"
            >
              Continue Shopping
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </>
  );
};

const Header = ({ cartCount }) => {
  return (
    <header className="app-header" data-testid="app-header">
      <div className="header-content">
        <Link to="/" className="logo" data-testid="logo-link">
          <ShoppingCart className="logo-icon" />
          <span className="logo-text">Vibe Commerce</span>
        </Link>
        <nav className="nav-links">
          <Link to="/" className="nav-link" data-testid="products-nav-link">
            Products
          </Link>
          <Link to="/cart" className="nav-link cart-link" data-testid="cart-nav-link">
            <ShoppingCart className="h-5 w-5" />
            <span>Cart</span>
            {cartCount > 0 && (
              <Badge className="cart-badge" data-testid="cart-count-badge">
                {cartCount}
              </Badge>
            )}
          </Link>
        </nav>
      </div>
    </header>
  );
};

function App() {
  const [cartCount, setCartCount] = useState(0);

  return (
    <div className="App">
      <BrowserRouter>
        <Header cartCount={cartCount} />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<ProductsPage cartCount={cartCount} setCartCount={setCartCount} />} />
            <Route path="/cart" element={<CartPage setCartCount={setCartCount} />} />
          </Routes>
        </main>
      </BrowserRouter>
    </div>
  );
}

export default App;