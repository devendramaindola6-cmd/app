import { useState, useEffect } from 'react';
import '@/App.css';
import { BrowserRouter, Routes, Route, Link, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { toast } from 'sonner';
import { Calendar, Clock, User, Sparkles, Video, Play, Trash2, Edit } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const LandingPage = () => {
  const [upcomingMasterclasses, setUpcomingMasterclasses] = useState([]);
  const [pastMasterclasses, setPastMasterclasses] = useState([]);
  const [showRegisterModal, setShowRegisterModal] = useState(false);
  const [selectedMasterclass, setSelectedMasterclass] = useState(null);
  const [formData, setFormData] = useState({ name: '', email: '', contact: '' });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchUpcomingMasterclasses();
    fetchPastMasterclasses();
  }, []);

  const fetchUpcomingMasterclasses = async () => {
    try {
      const response = await axios.get(`${API}/masterclasses`);
      setUpcomingMasterclasses(response.data);
    } catch (error) {
      console.error('Error fetching masterclasses:', error);
    }
  };

  const fetchPastMasterclasses = async () => {
    try {
      const response = await axios.get(`${API}/masterclasses/past`);
      setPastMasterclasses(response.data);
    } catch (error) {
      console.error('Error fetching past masterclasses:', error);
    }
  };

  const handleRegister = (masterclass) => {
    setSelectedMasterclass(masterclass);
    setShowRegisterModal(true);
  };

  const handleSubmitRegistration = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      await axios.post(`${API}/register`, {
        ...formData,
        masterclass_id: selectedMasterclass.id
      });
      
      toast.success('Registration successful! Check your email for details.');
      setShowRegisterModal(false);
      setFormData({ name: '', email: '', contact: '' });
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="landing-page">
      {/* Hero Section */}
      <section className="hero-section">
        <div className="hero-content">
          <div className="sparkle-icon">
            <Sparkles size={48} />
          </div>
          <h1 className="hero-title" data-testid="hero-title">Transform Your Skills</h1>
          <p className="hero-subtitle" data-testid="hero-subtitle">
            Join world-class masterclasses led by industry experts
          </p>
          <Button 
            className="hero-cta"
            data-testid="explore-masterclasses-btn"
            onClick={() => document.getElementById('upcoming').scrollIntoView({ behavior: 'smooth' })}
          >
            Explore Masterclasses
          </Button>
        </div>
      </section>

      {/* Upcoming Masterclasses */}
      <section className="masterclass-section" id="upcoming">
        <div className="section-header">
          <h2 className="section-title" data-testid="upcoming-section-title">Upcoming Masterclasses</h2>
          <p className="section-subtitle">Reserve your spot in our next sessions</p>
        </div>
        
        {upcomingMasterclasses.length === 0 ? (
          <div className="empty-state" data-testid="no-upcoming-masterclasses">
            <p>No upcoming masterclasses at the moment. Check back soon!</p>
          </div>
        ) : (
          <div className="masterclass-grid">
            {upcomingMasterclasses.map((mc) => (
              <div key={mc.id} className="masterclass-card" data-testid={`masterclass-card-${mc.id}`}>
                {mc.image_url && (
                  <div className="card-image">
                    <img src={mc.image_url} alt={mc.title} />
                  </div>
                )}
                <div className="card-content">
                  <h3 className="card-title" data-testid={`masterclass-title-${mc.id}`}>{mc.title}</h3>
                  <p className="card-description">{mc.description}</p>
                  
                  <div className="card-details">
                    <div className="detail-item">
                      <User size={16} />
                      <span>{mc.instructor}</span>
                    </div>
                    <div className="detail-item">
                      <Calendar size={16} />
                      <span>{new Date(mc.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}</span>
                    </div>
                    <div className="detail-item">
                      <Clock size={16} />
                      <span>{mc.time} • {mc.duration}</span>
                    </div>
                  </div>
                  
                  <Button 
                    className="register-btn"
                    data-testid={`register-btn-${mc.id}`}
                    onClick={() => handleRegister(mc)}
                  >
                    Register Now
                  </Button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Past Recordings */}
      {pastMasterclasses.length > 0 && (
        <section className="masterclass-section recordings-section">
          <div className="section-header">
            <h2 className="section-title" data-testid="past-recordings-title">Past Masterclass Recordings</h2>
            <p className="section-subtitle">Watch previous sessions on-demand</p>
          </div>
          
          <div className="masterclass-grid">
            {pastMasterclasses.map((mc) => (
              <div key={mc.id} className="masterclass-card recording-card" data-testid={`recording-card-${mc.id}`}>
                {mc.image_url && (
                  <div className="card-image recording-image">
                    <img src={mc.image_url} alt={mc.title} />
                    <div className="play-overlay">
                      <Play size={48} />
                    </div>
                  </div>
                )}
                <div className="card-content">
                  <h3 className="card-title">{mc.title}</h3>
                  <p className="card-description">{mc.description}</p>
                  
                  <div className="card-details">
                    <div className="detail-item">
                      <User size={16} />
                      <span>{mc.instructor}</span>
                    </div>
                    <div className="detail-item">
                      <Video size={16} />
                      <span>{mc.duration}</span>
                    </div>
                  </div>
                  
                  <Button 
                    className="register-btn"
                    data-testid={`access-recording-btn-${mc.id}`}
                    onClick={() => handleRegister(mc)}
                  >
                    Get Access
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Registration Modal */}
      <Dialog open={showRegisterModal} onOpenChange={setShowRegisterModal}>
        <DialogContent data-testid="registration-modal">
          <DialogHeader>
            <DialogTitle>Register for Masterclass</DialogTitle>
            <DialogDescription>
              {selectedMasterclass?.title}
            </DialogDescription>
          </DialogHeader>
          
          <form onSubmit={handleSubmitRegistration} className="registration-form">
            <div className="form-field">
              <Label htmlFor="name">Full Name *</Label>
              <Input
                id="name"
                data-testid="register-name-input"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                required
              />
            </div>
            
            <div className="form-field">
              <Label htmlFor="email">Email *</Label>
              <Input
                id="email"
                type="email"
                data-testid="register-email-input"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                required
              />
            </div>
            
            <div className="form-field">
              <Label htmlFor="contact">Contact Number *</Label>
              <Input
                id="contact"
                data-testid="register-contact-input"
                value={formData.contact}
                onChange={(e) => setFormData({ ...formData, contact: e.target.value })}
                required
              />
            </div>
            
            <Button 
              type="submit" 
              className="submit-btn"
              data-testid="submit-registration-btn"
              disabled={loading}
            >
              {loading ? 'Registering...' : 'Complete Registration'}
            </Button>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
};

const AdminPanel = () => {
  const navigate = useNavigate();
  const [masterclasses, setMasterclasses] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [editingMasterclass, setEditingMasterclass] = useState(null);
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    instructor: '',
    date: '',
    time: '',
    duration: '',
    image_url: '',
    recording_url: ''
  });

  useEffect(() => {
    fetchAllMasterclasses();
  }, []);

  const fetchAllMasterclasses = async () => {
    try {
      const response = await axios.get(`${API}/admin/masterclasses`);
      setMasterclasses(response.data);
    } catch (error) {
      console.error('Error fetching masterclasses:', error);
    }
  };

  const handleCreateOrUpdate = async (e) => {
    e.preventDefault();
    
    try {
      if (editingMasterclass) {
        await axios.put(`${API}/admin/masterclass/${editingMasterclass.id}`, formData);
        toast.success('Masterclass updated successfully');
      } else {
        await axios.post(`${API}/admin/masterclass`, formData);
        toast.success('Masterclass created successfully');
      }
      
      setShowModal(false);
      setEditingMasterclass(null);
      resetForm();
      fetchAllMasterclasses();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Operation failed');
    }
  };

  const handleEdit = (mc) => {
    setEditingMasterclass(mc);
    setFormData({
      title: mc.title,
      description: mc.description,
      instructor: mc.instructor,
      date: mc.date,
      time: mc.time,
      duration: mc.duration,
      image_url: mc.image_url || '',
      recording_url: mc.recording_url || ''
    });
    setShowModal(true);
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this masterclass?')) return;
    
    try {
      await axios.delete(`${API}/admin/masterclass/${id}`);
      toast.success('Masterclass deleted');
      fetchAllMasterclasses();
    } catch (error) {
      toast.error('Failed to delete masterclass');
    }
  };

  const resetForm = () => {
    setFormData({
      title: '',
      description: '',
      instructor: '',
      date: '',
      time: '',
      duration: '',
      image_url: '',
      recording_url: ''
    });
  };

  return (
    <div className="admin-panel">
      <div className="admin-header">
        <div>
          <h1 className="admin-title" data-testid="admin-title">Admin Panel</h1>
          <p className="admin-subtitle">Manage masterclasses</p>
        </div>
        <div className="admin-actions">
          <Button 
            variant="outline" 
            onClick={() => navigate('/')}
            data-testid="back-to-home-btn"
          >
            Back to Home
          </Button>
          <Button 
            onClick={() => {
              resetForm();
              setEditingMasterclass(null);
              setShowModal(true);
            }}
            data-testid="create-masterclass-btn"
          >
            Create Masterclass
          </Button>
        </div>
      </div>

      <div className="masterclasses-table">
        {masterclasses.length === 0 ? (
          <div className="empty-state" data-testid="no-masterclasses-admin">
            <p>No masterclasses yet. Create your first one!</p>
          </div>
        ) : (
          <div className="table-container">
            {masterclasses.map((mc) => (
              <div key={mc.id} className="table-row" data-testid={`admin-masterclass-${mc.id}`}>
                <div className="row-content">
                  <div>
                    <h3 className="row-title">{mc.title}</h3>
                    <p className="row-instructor">{mc.instructor}</p>
                  </div>
                  <div className="row-details">
                    <span>{new Date(mc.date).toLocaleDateString()}</span>
                    <span>{mc.time}</span>
                    <span>{mc.duration}</span>
                  </div>
                </div>
                <div className="row-actions">
                  <Button 
                    variant="ghost" 
                    size="sm"
                    data-testid={`edit-masterclass-${mc.id}`}
                    onClick={() => handleEdit(mc)}
                  >
                    <Edit size={16} />
                  </Button>
                  <Button 
                    variant="ghost" 
                    size="sm"
                    data-testid={`delete-masterclass-${mc.id}`}
                    onClick={() => handleDelete(mc.id)}
                  >
                    <Trash2 size={16} />
                  </Button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Create/Edit Modal */}
      <Dialog open={showModal} onOpenChange={setShowModal}>
        <DialogContent className="admin-modal" data-testid="masterclass-form-modal">
          <DialogHeader>
            <DialogTitle>
              {editingMasterclass ? 'Edit Masterclass' : 'Create Masterclass'}
            </DialogTitle>
          </DialogHeader>
          
          <form onSubmit={handleCreateOrUpdate} className="admin-form">
            <div className="form-field">
              <Label htmlFor="title">Title *</Label>
              <Input
                id="title"
                data-testid="form-title-input"
                value={formData.title}
                onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                required
              />
            </div>
            
            <div className="form-field">
              <Label htmlFor="description">Description *</Label>
              <Textarea
                id="description"
                data-testid="form-description-input"
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                rows={3}
                required
              />
            </div>
            
            <div className="form-field">
              <Label htmlFor="instructor">Instructor *</Label>
              <Input
                id="instructor"
                data-testid="form-instructor-input"
                value={formData.instructor}
                onChange={(e) => setFormData({ ...formData, instructor: e.target.value })}
                required
              />
            </div>
            
            <div className="form-row">
              <div className="form-field">
                <Label htmlFor="date">Date *</Label>
                <Input
                  id="date"
                  type="date"
                  data-testid="form-date-input"
                  value={formData.date}
                  onChange={(e) => setFormData({ ...formData, date: e.target.value })}
                  required
                />
              </div>
              
              <div className="form-field">
                <Label htmlFor="time">Time *</Label>
                <Input
                  id="time"
                  data-testid="form-time-input"
                  placeholder="e.g., 3:00 PM EST"
                  value={formData.time}
                  onChange={(e) => setFormData({ ...formData, time: e.target.value })}
                  required
                />
              </div>
            </div>
            
            <div className="form-field">
              <Label htmlFor="duration">Duration *</Label>
              <Input
                id="duration"
                data-testid="form-duration-input"
                placeholder="e.g., 90 mins"
                value={formData.duration}
                onChange={(e) => setFormData({ ...formData, duration: e.target.value })}
                required
              />
            </div>
            
            <div className="form-field">
              <Label htmlFor="image_url">Image URL</Label>
              <Input
                id="image_url"
                data-testid="form-image-url-input"
                value={formData.image_url}
                onChange={(e) => setFormData({ ...formData, image_url: e.target.value })}
              />
            </div>
            
            <div className="form-field">
              <Label htmlFor="recording_url">Recording URL (for past events)</Label>
              <Input
                id="recording_url"
                data-testid="form-recording-url-input"
                value={formData.recording_url}
                onChange={(e) => setFormData({ ...formData, recording_url: e.target.value })}
              />
            </div>
            
            <Button type="submit" className="submit-btn" data-testid="submit-masterclass-btn">
              {editingMasterclass ? 'Update Masterclass' : 'Create Masterclass'}
            </Button>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
};

function App() {
  return (
    <BrowserRouter>
      <div className="App">
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/admin" element={<AdminPanel />} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}

export default App;