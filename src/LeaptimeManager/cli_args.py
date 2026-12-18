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

# import the necessary modules!
import argparse
import gettext
import locale


# i18n
APP = '@appname@'
LOCALE_DIR = "@localedir@"
locale.bindtextdomain(APP, LOCALE_DIR)
gettext.bindtextdomain(APP, LOCALE_DIR)
gettext.textdomain(APP)
_ = gettext.gettext

description = _("Aiming to be an all-in-one, friendly to new-users, GUI based backup manager for Debian/Ubuntu based systems.")

def command_line_args():
	# Parse arguments
	parser = argparse.ArgumentParser(prog=APP, description=description, conflict_handler='resolve')
	
	parser.add_argument('-g', '--gui', action='store_true', dest='start_window', default=False, help=_("Start GUI window"))
	parser.add_argument('-v', '--verbose', action='store_true', dest='show_debug', default=False, help=_("Print debug messages to stdout i.e. terminal"))
	parser.add_argument('-V', '--version', action='store_true', dest='show_version', default=False, help=_("Show version and exit"))
	
	parser.set_defaults(operation=None)
	groups = parser.add_subparsers(dest="feature")
	apt = groups.add_parser("apt", help=_("Back up and restore APT packages"))
	apt_operations = apt.add_subparsers(dest="operation")
	apt_operations.required = True
	apt_backup = apt_operations.add_parser(
		"backup",
		help=_("Export manually installed APT packages"),
		description=_("Save a restore-compatible list of manually installed APT packages, excluding packages recorded by the OS installer when that record is available."),
	)
	apt_backup.add_argument(
		"-o", "--output", required=True, metavar="FILE",
		help=_("Write the package list to a new file"),
	)

	apt_restore = apt_operations.add_parser(
		"restore", help=_("Restore packages from a saved APT package list"),
	)
	apt_restore.add_argument("input", metavar="FILE", help=_("Saved package list"))
	apt_restore.add_argument(
		"-p", "--package", action="append", metavar="NAME",
		help=_("Restore only this package from the list. Repeat for multiple packages."),
	)
	confirmation = apt_restore.add_mutually_exclusive_group()
	confirmation.add_argument("-y", "--yes", action="store_true", help=_("Install without prompting"))
	confirmation.add_argument(
		"-n", "--dry-run", action="store_true", help=_("Simulate the restore without installing packages"),
	)

	from LeaptimeManager.apt_schedule import FREQUENCIES

	schedule = apt_operations.add_parser("schedule", help=_("Manage recurring APT backups"))
	actions = schedule.add_subparsers(dest="schedule_action", metavar="{set,status,disable,run}")
	actions.required = True
	configure = actions.add_parser("set", help=_("Create or change the backup schedule"))
	configure.add_argument("--frequency", required=True, choices=FREQUENCIES)
	configure.add_argument("--destination", required=True, metavar="DIRECTORY")
	actions.add_parser("status", help=_("Show the current schedule and last result"))
	actions.add_parser("disable", help=_("Disable recurring exports"))
	actions.add_parser("run", help=_("Export once using the enabled schedule"))

	return parser
