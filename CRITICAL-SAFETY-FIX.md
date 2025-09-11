# 🚨 CRITICAL SAFETY FIX - Version 04.18

## URGENT SECURITY ISSUE DISCOVERED AND FIXED

### 🔍 **What Was Wrong:**
- The app was using `rclone sync` by default
- `rclone sync` **ALWAYS DELETES** files in destination not in source
- This happened even when the "Delete files not in source" checkbox was UNCHECKED
- The `--delete-during` flag was redundant - deletion was happening anyway

### ⚠️ **Impact:**
- Files in your S3 bucket may have been deleted during sync operations
- This occurred regardless of the GUI checkbox setting
- The log message you saw: "not deleting directories as there were IO errors" indicates rclone was trying to delete

### ✅ **What's Fixed (Version 04.18):**
1. **SAFE BY DEFAULT**: Now uses `rclone copy` when delete is disabled
2. **EXPLICIT MODE**: Only uses `rclone sync` when deletion is explicitly requested
3. **CLEAR WARNINGS**: Added prominent warnings about delete mode
4. **Mode LOGGING**: Shows "SAFE MODE" or "DELETE MODE" clearly in logs

### 🛡️ **New Behavior:**
- **Checkbox UNCHECKED** (default): Uses `rclone copy` - NO files deleted ✅
- **Checkbox CHECKED**: Uses `rclone sync` - Files WILL be deleted ⚠️

### 📝 **Commands Used:**
- **Safe mode**: `rclone copy source dest` (preserves all destination files)
- **Delete mode**: `rclone sync source dest` (deletes files not in source)

### 🔧 **Immediate Action Taken:**
- Backed up original code: `rclone_manager.py.backup-before-safety-fix`
- Updated to Version 04.18 with critical safety fix
- Added explicit logging to show which mode is active

### 💡 **Recommendation:**
- Always run a **DRY RUN** first to see what would happen
- Check the log messages to confirm "SAFE MODE" or "DELETE MODE"
- Be very careful when enabling "Delete files not in source" checkbox

### 🎯 **Key Takeaway:**
`rclone sync` vs `rclone copy`:
- **sync** = source and destination become IDENTICAL (files deleted)
- **copy** = files are copied but destination files are PRESERVED

This fix ensures the app behaves as users expect based on the GUI settings.
