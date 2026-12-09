// frontend/src/components/EditDepartmentModal.jsx
import React, { useState, useEffect } from 'react'
import Select from 'react-select'

const selectStyles = {
  control: (base, state) => ({
    ...base,
    backgroundColor: state.isFocused ? '#ffffff' : '#f8fafc',
    borderColor: state.isFocused ? '#2563eb' : '#cbd5e1',
    boxShadow: state.isFocused ? '0 0 0 3px rgba(37, 99, 235, 0.15)' : 'none',
    borderRadius: '6px',
    minHeight: '38px',
  }),
  menuPortal: (base) => ({ ...base, zIndex: 3000 }),
  menu: (base) => ({
    ...base,
    backgroundColor: '#ffffff',
    border: '1px solid #cbd5e1',
    borderRadius: '6px',
  }),
  option: (base, state) => ({
    ...base,
    backgroundColor: state.isSelected
      ? '#2563eb'
      : state.isFocused
        ? '#f1f5f9'
        : '#ffffff',
    color: state.isSelected ? '#ffffff' : '#1e293b',
  }),
  singleValue: (base) => ({ ...base, color: '#0f172a' }),
  input: (base) => ({ ...base, color: '#0f172a' }),
  placeholder: (base) => ({ ...base, color: '#64748b' }),
}

function EditDepartmentModal({
  department,
  allUsers,
  allDepartments,
  onSave,
  onClose,
  isSaving,
  onDelete,
}) {
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [parent, setParent] = useState(null)
  const [manager, setManager] = useState(null)

  const userOptions = allUsers.map((user) => ({
    value: user.id,
    label: `${user.first_name} ${user.last_name} (${user.username})`,
  }))

  // กรอง Department ที่กำลังแก้ไขออกไป เพื่อป้องกันการสร้าง Loop
  const departmentOptions = allDepartments
    .filter((d) => d.id !== department?.id)
    .map((dept) => ({
      value: dept.id,
      label: dept.name,
    }))

  useEffect(() => {
    if (department) {
      setName(department.name)
      setDescription(department.description || '')

      const matchedParent = allDepartments.find(
        (dept) => dept.id === department.parent && dept.id !== department.id
      )
      setParent(
        matchedParent
          ? { value: matchedParent.id, label: matchedParent.name }
          : null
      )

      const matchedManager = allUsers.find((u) => u.id === department.manager)
      setManager(
        matchedManager
          ? {
              value: matchedManager.id,
              label: `${matchedManager.first_name} ${matchedManager.last_name} (${matchedManager.username})`,
            }
          : null
      )
    }
  }, [department, allDepartments, allUsers])

  if (!department) {
    return null
  }

  const handleSave = (e) => {
    e.preventDefault()
    const updatedData = {
      name,
      description,
      parent: parent ? parent.value : null,
      manager: manager ? manager.value : null,
    }
    onSave(department.id, updatedData)
  }

  const handleDelete = () => {
    if (
      window.confirm(
        `Are you sure you want to delete "${department.name}"? This action cannot be undone.`
      )
    ) {
      onDelete(department.id)
    }
  }

  return (
    <div className='dept-modal-overlay' onClick={onClose}>
      <div
        className='modal-content dept-edit-modal'
        onClick={(e) => e.stopPropagation()}
      >
        <div className='modal-header'>
          <h2>Edit Department: {department.name}</h2>
          <button
            type='button'
            className='modal-close-button'
            onClick={onClose}
            aria-label='Close modal'
          >
            &times;
          </button>
        </div>

        <form onSubmit={handleSave} className='modal-form'>
          <div className='modal-body-scrollable'>
            <div className='form-card'>
              <div className='form-group'>
                <label htmlFor='editDeptName'>Department Name</label>
                <input
                  id='editDeptName'
                  type='text'
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </div>
              <div className='form-group'>
                <label htmlFor='editDeptDescription'>Description</label>
                <textarea
                  id='editDeptDescription'
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                />
              </div>
              <div className='form-group'>
                <label htmlFor='editDeptParent'>Parent Department</label>
                <Select
                  inputId='editDeptParent'
                  options={departmentOptions}
                  isClearable
                  className='multi-select-container'
                  classNamePrefix='multi-select'
                  menuPortalTarget={document.body}
                  styles={selectStyles}
                  value={parent}
                  onChange={setParent}
                />
              </div>
              <div className='form-group'>
                <label htmlFor='editDeptManager'>Manager</label>
                <Select
                  inputId='editDeptManager'
                  options={userOptions}
                  isClearable
                  className='multi-select-container'
                  classNamePrefix='multi-select'
                  menuPortalTarget={document.body}
                  styles={selectStyles}
                  value={manager}
                  onChange={setManager}
                />
              </div>
            </div>
          </div>

          <div className='modal-footer'>
            <button
              type='button'
              className='btn-delete-dept'
              onClick={handleDelete}
              disabled={isSaving}
            >
              Delete Department
            </button>
            <button
              type='submit'
              className='btn-save-dept'
              disabled={isSaving}
            >
              {isSaving ? 'Saving...' : 'Save Changes'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default EditDepartmentModal
