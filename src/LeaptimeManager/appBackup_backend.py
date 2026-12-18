# Copyright (C) 2021-2024 Himadri Sekhar Basu <hsb10@iitbbs.ac.in>
# 
# This file is part of LeapTime Manager.
# 
# LeapTime Manager is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
# 
# LeapTime Manager is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
# 
# You should have received a copy of the GNU General Public License
# along with LeapTime Manager. If not, see <http://www.gnu.org/licenses/>
# or write to the Free Software Foundation, Inc., 51 Franklin Street,
# Fifth Floor, Boston, MA 02110-1301, USA..
# 
# Author: Himadri Sekhar Basu <hsb10@iitbbs.ac.in>
#
# A shameless partial rip-off from MintBackup tool

# import the necessary modules!
import os
import random
import re
import string
import time
import gzip
import gettext
import apt_pkg
import logging
import locale

# imports from current package
from LeaptimeManager.cli_args import APP, LOCALE_DIR

# i18n
locale.bindtextdomain(APP, LOCALE_DIR)
gettext.bindtextdomain(APP, LOCALE_DIR)
gettext.textdomain(APP)
_ = gettext.gettext

# logger
module_logger = logging.getLogger('LeaptimeManager.appBackup_backend')

# Accept Debian package names with an optional architecture qualifier.
PACKAGE_NAME = re.compile(r"[a-z0-9][a-z0-9+.-]+(?::[a-z0-9][a-z0-9-]*)?")

class AppBackup_backend():
	def __init__(self) -> None:
		from LeaptimeManager.database_rw import appbackup_db

		self.db_manager = appbackup_db()

	@staticmethod
	def backup_pkg_list(cache):
		installer_log = "/var/log/installer/initial-status.gz"
		try:
			with gzip.open(installer_log, "rt", encoding="utf-8") as source:
				initial_packages = {
					line[9:].strip() for line in source if line.startswith("Package: ")
				}
		except FileNotFoundError:
			initial_packages = set()

		depcache = apt_pkg.DepCache(cache)
		return sorted({
			pkg.name for pkg in cache.packages
			if pkg.current_ver and not depcache.is_auto_installed(pkg)
			and pkg.name not in initial_packages
		})

	@staticmethod
	def write_package_list(file_path, packages, mode="w"):
		with open(file_path, mode, encoding="utf-8") as output:
			for name in packages:
				output.write("%s\tinstall\n" % name)

	@staticmethod
	def read_package_list(file_path):
		packages = {}
		with open(file_path, encoding="utf-8") as source:
			for number, line in enumerate(source, 1):
				line = line.strip()
				if not line or line.startswith("#"):
					continue
				fields = line.split()
				if (len(fields) != 2 or fields[1] != "install"
						or not PACKAGE_NAME.fullmatch(fields[0])):
					raise ValueError(_("Invalid package selection on line %d.") % number)
				packages[fields[0]] = None
		return list(packages)

	@staticmethod
	def restore_candidates(cache, names):
		"""Yield each missing package and its downloadable candidate, if available."""
		depcache = apt_pkg.DepCache(cache)
		for name in names:
			if name not in cache:
				yield name, None
				continue
			package = cache[name]
			if not package.current_ver:
				candidate = depcache.get_candidate_ver(package)
				yield name, candidate if candidate and candidate.downloadable else None

	def create_installed_pkg_list(self, cache):
		from gi.repository import GLib

		self.cache = cache
		self.installed_packages = self.backup_pkg_list(self.cache)
		package_records = apt_pkg.PackageRecords(self.cache)
		installed_pkg_list = []
		try:
			for name in self.installed_packages:
				if name in self.cache:
						pkg = self.cache[name]
						if pkg.current_ver:
							package_records.lookup(pkg.version_list[0].translated_description.file_list[0])
							desc = "%s\n<small>%s</small>" % (pkg.name, GLib.markup_escape_text(package_records.short_desc))
							installed_pkg_list.append([True, pkg.name, desc])
		except Exception as e:
			print(e)
		
		module_logger.debug("Found manually installed Packages: %s" % installed_pkg_list)
		return installed_pkg_list
	
	def pkg_backup_save_to_file(self, backup_name, backup_dest, cache, repeat=""):
		# Save the package selection
		uuid = ''.join(random.choice(string.digits+string.ascii_letters) for _ in range(8))
		time_now = time.localtime()
		self.timestamp = time.strftime("%Y-%m-%d %H:%M", time_now)
		self.filename = backup_name+"_"+time.strftime("%Y-%m-%d-%H%M", time_now)+"-packages.list"
		file_path = os.path.join(backup_dest, self.filename)
		installed_pkg_list = self.create_installed_pkg_list(cache)
		self.write_package_list(file_path, (row[1] for row in installed_pkg_list if row[0]))
		self.repeat = ""
		app_backup_dict = {
			"uuid" : uuid,
			"name" : backup_name,
			"filename" : self.filename,
			"created" : self.timestamp,
			"repeat" : self.repeat,
			"location" : backup_dest,
			"last_run" : self.timestamp
		}

		self.app_db_list.append(app_backup_dict)
		self.db_manager.write_db(self.app_db_list)

	def execute_scheduled_backup(self, backup_name, backup_dest, cache):
		"""Execute a scheduled backup and update the last_run timestamp."""
		uuid = ''.join(random.choice(string.digits+string.ascii_letters) for _ in range(8))
		time_now = time.localtime()
		timestamp = time.strftime("%Y-%m-%d %H:%M", time_now)
		filename = backup_name+"_"+time.strftime("%Y-%m-%d-%H%M", time_now)+"-packages.list"
		file_path = os.path.join(backup_dest, filename)
		installed_pkg_list = self.create_installed_pkg_list(cache)

		try:
			with open(file_path, "w") as f:
				for row in installed_pkg_list:
					if row[0]:
						f.write("%s\t%s\n" % (row[1], "install"))

			module_logger.info(_("Scheduled backup executed: %s") % backup_name)
			return True
		except Exception as e:
			module_logger.error(_("Failed to execute scheduled backup %s: %s") % (backup_name, str(e)))
			return False
	
	def back_compat(self):
		# Do a backward compatibility check
		module_logger.debug(_("Checking backward compatibility of app backups."))
		self.app_db_list = self.db_manager.read_db()
		self.temp_app_db_list = []
		for backup in self.app_db_list:
			if (not "uuid" in backup) or (len(backup["uuid"]) != 8) :
				module_logger.warning(_("Selected app backup was created using an older version. This backup will now be updated to work with the current version. But, there is a possibility that it might not work. Check the logs and report any issue."))
				backup["uuid"] = ''.join(random.choice(string.digits+string.ascii_letters) for _ in range(8))

			# Add last_run field if missing for backward compatibility
			if "last_run" not in backup:
				backup["last_run"] = backup.get("created", "")

			app_backup_dict = {
				"uuid" : backup["uuid"],
				"name" : backup["name"],
				"filename" : backup["filename"],
				"created" : backup["created"],
				"repeat" : backup["repeat"],
				"location" : backup["location"],
				"last_run" : backup["last_run"]
			}

			self.temp_app_db_list.append(app_backup_dict)
			self.db_manager.write_db(self.temp_app_db_list)
