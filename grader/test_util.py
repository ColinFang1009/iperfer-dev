import os
import sys
import subprocess
import optparse
from subproc_util import time_procs


def points(points):
    """
    A decorator that adds _points attribute to the applied function.
    """

    def decorator(func):
        func._points = points
        return func

    return decorator


def get_safe_cmd(cmd, net_jail=False):
    """Get a 'safe' version of the given command to execute."""
    # net_jail_cmd = ["sudo", "ip", "netns", "exec", "jail"]
    # student_user_cmd = ["sudo", "-u", "student"]
    # ret = student_user_cmd + cmd
    # if net_jail:
    #     return net_jail_cmd + ret
    # return ret

    # Since we don't execute the students' code on a shared server
    # we don't have to worry about it being malicious or accessing
    # resources it shouldn't be. Keeping this function around
    # in case we need it in the future.
    return cmd


def search_for_pattern(pattern, output):
    if isinstance(output, bytes):
        output = output.decode("utf-8")
    for line in output.splitlines():
        if pattern in line:
            return True
    return False


def compile_assignment():
    clean_cmd = get_safe_cmd(["make", "clean", "-s", "-C", "./iPerfer"], net_jail=True)
    make_cmd = get_safe_cmd(["make", "-s", "-C", "./iPerfer"], net_jail=True)
    compile_clean_failed_msg = (
        "### Compile cleanup failed. "
        'Make sure your Makefile can do "make clean" correctly. \n'
    )
    compile_failed_msg = (
        "### Compile failed. "
        "Make sure that your iPerfer executable can be compiled successfully using the `make` command in the iPerfer folder. \n"
    )

    compile_succeeded_msg = "### Compile succeeded.\n"
    try:
        # Time the make command, for safety
        # If they call sudo it'll ask for a password
        make_proc = subprocess.Popen(
            clean_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
        )
        # Make shouldn't take longer than 5 seconds
        success = time_procs([make_proc], 5)
        if not success:
            print(compile_clean_failed_msg)
            print(make_proc.communicate()[0])
            return False

        make_proc = subprocess.Popen(
            make_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
        )
        # Make shouldn't take longer than 5 seconds
        success = time_procs([make_proc], 5)
        if not success:
            print(compile_failed_msg)
            print(make_proc.communicate()[0])
            return False
        print(compile_succeeded_msg)
        return True
    except subprocess.CalledProcessError as exc:
        print(exc.output)
        return False


def get_opts():
    DEFAULT_PORT = "2333"
    usage = "Usage: sudo ./a1_auto_utm [options] or sudo ./a1_auto_vb [options]"
    parser = optparse.OptionParser(usage=usage)

    port_msg = (
        "Provide a custom port for testing. "
        "The default port number is within the valid range."
    )
    parser.add_option("-p", "--port", dest="port", default=DEFAULT_PORT, help=port_msg)

    verbose_msg = "Specify whether to be verbose in output, for debugging"
    parser.add_option(
        "-v",
        "--verbose",
        dest="verbose",
        action="store_true",
        default=False,
        help=verbose_msg,
    )

    (opts, args) = parser.parse_args()

    if args:
        print("Error: invalid input args.")
        parser.print_help()
        raise Exception("Error parsing arguments to the tester executable. \n")

    return opts
