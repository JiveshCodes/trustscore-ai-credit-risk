import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';
import { Search, Plus, Trash2, Edit2, ShieldAlert, X, AlertCircle } from 'lucide-react';

const CustomerManagement = () => {
  const { user, formatCurrency, currency } = useAuth();
  
  const [customers, setCustomers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [error, setError] = useState('');
  const [schema, setSchema] = useState(null);
  
  // Form states
  const [isOpen, setIsOpen] = useState(false);
  const [isEdit, setIsEdit] = useState(false);
  const [selectedId, setSelectedId] = useState(null);
  
  const [formData, setFormData] = useState({
    name: '',
    age: '',
    gender: 'Male',
    annual_income: '',
    employment_type: 'Full-time',
    years_of_employment: '',
    credit_score: '',
    existing_loans: 0,
    debt_to_income_ratio: ''
  });

  const fetchCustomers = async (searchVal = '') => {
    try {
      const url = searchVal ? `/api/v1/customers/?search=${searchVal}` : '/api/v1/customers/';
      const res = await axios.get(url);
      setCustomers(res.data);
    } catch (err) {
      console.error(err);
      setError('Failed to fetch customer directory.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const fetchSchemaAndCustomers = async () => {
      try {
        const schemaRes = await axios.get('/api/v1/schema');
        setSchema(schemaRes.data);
      } catch (err) {
        console.error('Failed to load schema', err);
      }
      fetchCustomers();
    };
    fetchSchemaAndCustomers();
  }, []);

  const handleSearch = (e) => {
    const val = e.target.value;
    setSearch(val);
    fetchCustomers(val);
  };

  const getInitialFormData = (customer = null) => {
    const defaultData = {
      name: customer?.name || '',
      age: customer?.age || '',
      gender: customer?.gender || 'Male',
      annual_income: customer?.annual_income || '',
      employment_type: customer?.employment_type || 'Full-time',
      years_of_employment: customer?.years_of_employment || '',
      credit_score: customer?.credit_score || '',
      existing_loans: customer?.existing_loans || 0,
      debt_to_income_ratio: customer?.debt_to_income_ratio || ''
    };
    
    if (schema) {
      const allFeatures = [
        ...schema.features.numerical.filter(f => f.belongs_to === 'customer'),
        ...schema.features.categorical.filter(f => f.belongs_to === 'customer')
      ];
      const baseFields = ["age", "gender", "annual_income", "employment_type", "years_of_employment", "credit_score", "existing_loans", "debt_to_income_ratio"];
      
      allFeatures.forEach(f => {
        if (!baseFields.includes(f.name)) {
          defaultData[f.name] = customer?.additional_features?.[f.name] ?? f.default ?? '';
        }
      });
    }
    return defaultData;
  };

  const handleOpenCreate = () => {
    setIsEdit(false);
    setSelectedId(null);
    setFormData(getInitialFormData());
    setIsOpen(true);
  };

  const handleOpenEdit = (customer) => {
    setIsEdit(true);
    setSelectedId(customer.id);
    setFormData(getInitialFormData(customer));
    setIsOpen(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    
    // Core built-in attributes
    const baseFields = ["name", "age", "gender", "annual_income", "employment_type", "years_of_employment", "credit_score", "existing_loans", "debt_to_income_ratio"];
    const payload = {
      name: formData.name,
      age: parseInt(formData.age, 10) || 0,
      gender: formData.gender,
      annual_income: parseFloat(formData.annual_income) || 0,
      employment_type: formData.employment_type,
      years_of_employment: parseInt(formData.years_of_employment, 10) || 0,
      credit_score: parseInt(formData.credit_score, 10) || 600,
      existing_loans: parseInt(formData.existing_loans, 10) || 0,
      debt_to_income_ratio: parseFloat(formData.debt_to_income_ratio) || 0,
      additional_features: {}
    };

    // Serialize custom dynamic attributes
    Object.keys(formData).forEach(key => {
      if (!baseFields.includes(key)) {
        const numFeature = schema?.features?.numerical?.find(f => f.name === key);
        if (numFeature) {
          payload.additional_features[key] = numFeature.type === 'int' ? (parseInt(formData[key], 10) || 0) : (parseFloat(formData[key]) || 0);
        } else {
          payload.additional_features[key] = formData[key];
        }
      }
    });

    try {
      if (isEdit) {
        await axios.put(`/api/v1/customers/${selectedId}`, payload);
      } else {
        await axios.post('/api/v1/customers/', payload);
      }
      setIsOpen(false);
      fetchCustomers(search);
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.detail || 'Error saving customer profile.');
    }
  };

  const handleDelete = async (id) => {
    if (user.role !== 'Admin') {
      alert('Security violation: Only Admins can delete customer records.');
      return;
    }
    if (!window.confirm('Are you sure you want to delete this customer record? All associated loan evaluations will be deleted.')) {
      return;
    }
    
    try {
      await axios.delete(`/api/v1/customers/${id}`);
      fetchCustomers(search);
    } catch (err) {
      console.error(err);
      setError('Failed to delete customer.');
    }
  };

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-7 rounded-3xl bg-gradient-to-r from-indigo-100/90 via-purple-100/80 to-pink-100/80 dark:from-slate-900/90 dark:via-indigo-950/40 dark:to-purple-950/40 border border-indigo-200/80 dark:border-white/10 backdrop-blur-xl shadow-[0_10px_30px_rgba(99,102,241,0.12)]">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-black uppercase tracking-widest bg-gradient-to-r from-brand-500/15 via-purple-500/15 to-pink-500/15 text-brand-600 dark:text-brand-400 border border-brand-500/30">
              <Plus size={14} className="text-brand-500 animate-pulse" />
              Borrower Management
            </span>
          </div>
          <h1 className="text-3xl font-black tracking-tight bg-gradient-to-r from-slate-900 via-brand-600 to-purple-600 dark:from-white dark:via-brand-300 dark:to-purple-300 bg-clip-text text-transparent">
            Customer Directory
          </h1>
          <p className="text-sm font-medium text-slate-600 dark:text-slate-300 mt-1">
            Manage corporate and retail lending customer risk profiles with live multi-metric scoring.
          </p>
        </div>
        <button
          onClick={handleOpenCreate}
          className="flex items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-brand-600 via-indigo-600 to-purple-600 hover:from-brand-500 hover:to-purple-500 text-white font-black text-xs px-5 py-3.5 shadow-lg shadow-brand-500/30 uppercase tracking-wider transition-all hover:scale-[1.02] active:scale-95 self-start sm:self-auto"
        >
          <Plus size={16} />
          <span>Add Customer Profile</span>
        </button>
      </div>

      {error && (
        <div className="rounded-2xl bg-rose-500/15 border border-rose-500/30 p-4 text-rose-600 dark:text-rose-400 flex items-center gap-3 text-xs font-bold shadow-sm animate-shake">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      {/* Search & Listing */}
      <div className="card-purple rounded-3xl p-7 border-t-4 border-t-purple-500 transition-all">
        <div className="relative max-w-md mb-6">
          <span className="absolute inset-y-0 left-0 flex items-center pl-3.5 text-brand-500">
            <Search size={18} />
          </span>
          <input
            type="text"
            value={search}
            onChange={handleSearch}
            className="w-full bg-gradient-to-r from-white via-indigo-50/60 to-white dark:bg-slate-900 border border-indigo-200/80 dark:border-slate-800 rounded-xl pl-11 pr-4 py-2.5 outline-none focus:border-brand-500 focus:shadow-[0_0_20px_rgba(249,115,22,0.28)] text-sm text-indigo-950 dark:text-white font-semibold placeholder:text-slate-400 transition-all"
            placeholder="Search customer by name..."
          />
        </div>

        {loading ? (
          <div className="flex flex-col items-center justify-center py-12">
            <div className="h-6 w-6 animate-spin rounded-full border-2 border-brand-500 border-t-transparent"></div>
          </div>
        ) : customers.length === 0 ? (
          <div className="text-center py-12 text-slate-400">
            No customers found matching the search criteria.
          </div>
        ) : (
          <div className="overflow-x-auto rounded-2xl border border-indigo-200/70 dark:border-slate-800/80 shadow-sm">
            <table className="w-full text-left border-collapse text-sm">
              <thead>
                <tr className="border-b-2 border-indigo-200 dark:border-slate-800 bg-gradient-to-r from-indigo-500/15 via-purple-500/15 to-pink-500/15 text-indigo-900 dark:text-indigo-300 font-extrabold uppercase tracking-wider text-[11px]">
                  <th className="py-4 pl-5 pr-4">Full Name</th>
                  <th className="py-4 px-4">Age/Gender</th>
                  <th className="py-4 px-4">Annual Income</th>
                  <th className="py-4 px-4">Credit Score</th>
                  <th className="py-4 px-4">Debt-to-Income</th>
                  <th className="py-4 px-4">Employment</th>
                  <th className="py-4 pl-4 pr-5 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-indigo-100 dark:divide-slate-850">
                {customers.map((c) => (
                  <tr key={c.id} className="text-slate-800 dark:text-slate-100 font-medium hover:bg-gradient-to-r hover:from-brand-500/15 hover:via-purple-500/15 hover:to-pink-500/15 transition-all odd:bg-white/90 even:bg-indigo-50/40 dark:odd:bg-transparent dark:even:bg-slate-900/30">
                    <td className="py-4 pl-5 pr-4 font-bold text-indigo-950 dark:text-white text-base">{c.name}</td>
                    <td className="py-4 px-4 text-slate-700 dark:text-slate-200">{c.age} / {c.gender}</td>
                    <td className="py-4 px-4 font-bold text-slate-900 dark:text-white">{formatCurrency(c.annual_income)}</td>
                    <td className="py-4 px-4 font-black text-brand-600 dark:text-brand-400">{c.credit_score}</td>
                    <td className="py-4 px-4 font-bold">{(c.debt_to_income_ratio * 100).toFixed(1)}%</td>
                    <td className="py-4 px-4 text-slate-700 dark:text-slate-200">{c.employment_type} ({c.years_of_employment}y)</td>
                    <td className="py-4 pl-4 text-right flex items-center justify-end gap-2">
                      <button
                        onClick={() => handleOpenEdit(c)}
                        className="rounded-lg p-2 text-slate-600 dark:text-slate-300 hover:bg-brand-500/10 hover:text-brand-500 transition-all"
                        title="Edit Customer"
                      >
                        <Edit2 size={16} />
                      </button>
                      <button
                        onClick={() => handleDelete(c.id)}
                        disabled={user.role !== 'Admin'}
                        className={`rounded-lg p-2 ${
                          user.role === 'Admin'
                            ? 'text-rose-500 hover:bg-rose-50 dark:hover:bg-rose-950/20'
                            : 'text-slate-300 dark:text-slate-700 cursor-not-allowed'
                        }`}
                        title={user.role === 'Admin' ? 'Delete Customer' : 'Deletion restricted to Admins'}
                      >
                        <Trash2 size={15} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Slide-over Form Overlay */}
      {isOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-end bg-slate-950/60 backdrop-blur-sm">
          <div className="h-full w-full max-w-md bg-white dark:bg-slate-950 p-6 shadow-2xl border-l border-slate-200 dark:border-slate-900 flex flex-col justify-between overflow-y-auto">
            
            {/* Header */}
            <div>
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-lg font-bold text-slate-950 dark:text-white">
                  {isEdit ? 'Modify Profile' : 'New Customer Profile'}
                </h3>
                <button
                  onClick={() => setIsOpen(false)}
                  className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-900"
                >
                  <X size={20} />
                </button>
              </div>

              {/* Form fields */}
              <form id="customer-form" onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-500 mb-1">Full Name</label>
                  <input
                    type="text"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-4 py-2.5 outline-none focus:border-brand-500 text-sm dark:text-white"
                    required
                  />
                </div>

                {schema && (
                  <div className="grid grid-cols-2 gap-4">
                    {[
                      ...schema.features.numerical.filter(f => f.belongs_to === 'customer'),
                      ...schema.features.categorical.filter(f => f.belongs_to === 'customer')
                    ].map((feature) => {
                      const isCategorical = 'options' in feature;
                      return (
                        <div key={feature.name} className="col-span-1">
                          <label className="block text-xs font-semibold text-slate-500 mb-1">
                            {feature.label}
                          </label>
                          {isCategorical ? (
                            <select
                              value={formData[feature.name] ?? feature.default}
                              onChange={(e) => setFormData({ ...formData, [feature.name]: e.target.value })}
                              className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-4 py-2.5 outline-none focus:border-brand-500 text-sm dark:text-white"
                            >
                              {feature.options.map((opt) => (
                                <option key={opt} value={opt}>{opt}</option>
                              ))}
                            </select>
                          ) : (
                            <input
                              type="number"
                              step={feature.type === 'float' ? '0.01' : '1'}
                              min={feature.min ?? undefined}
                              max={feature.max ?? undefined}
                              value={formData[feature.name] ?? ''}
                              onChange={(e) => setFormData({ ...formData, [feature.name]: e.target.value })}
                              className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-4 py-2.5 outline-none focus:border-brand-500 text-sm dark:text-white"
                              required
                            />
                          )}
                        </div>
                      );
                    })}
                  </div>
                )}
              </form>
            </div>

            {/* Bottom Actions */}
            <div className="flex gap-4 border-t border-slate-100 dark:border-slate-900 pt-6 mt-6">
              <button
                type="button"
                onClick={() => setIsOpen(false)}
                className="flex-1 rounded-xl border border-slate-200 dark:border-slate-850 hover:bg-slate-50 text-slate-600 dark:text-slate-350 dark:hover:bg-slate-900 font-semibold py-2.5 text-sm"
              >
                Cancel
              </button>
              <button
                type="submit"
                form="customer-form"
                className="flex-1 rounded-xl bg-brand-500 hover:bg-brand-600 text-white font-semibold py-2.5 text-sm shadow-md"
              >
                {isEdit ? 'Save Changes' : 'Register Customer'}
              </button>
            </div>

          </div>
        </div>
      )}
    </div>
  );
};

export default CustomerManagement;
